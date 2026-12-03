#!/usr/bin/env python3
"""Serve the customer console and exercise a released gateway on local Docker."""

import argparse
import hashlib
import json
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from collections import deque
from collections.abc import Collection, Iterator
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from types import FrameType
from typing import Any
from uuid import uuid4

from .dropins import (
    MAX_CASES,
    DropIn,
    Revision,
    TestCase,
    file_changes,
    read_cases,
    read_folder,
    write_candidate,
)

ROOT = Path(__file__).resolve().parent
IMAGE = "llmgw:0.7.0"
SOURCE = "614c9d5f88cd5f372a06a3c58e7e9376c46044d1"
HISTORY_LIMIT = 60
APP_ROUTES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/app.css": ("app.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
}
API_ACTIONS = {
    "run",
    "compare",
    "drill",
    "test-policy",
    "sample-policy",
    "review-policy",
    "apply-policy",
    "test-plugins",
    "review-plugins",
    "apply-plugins",
}
REQUEST_ID = re.compile(r"[0-9a-f]{32}")
STAGE = {"request", "response"}
EVENTS = {"started", "completed", "failed", "timed_out", "cleanup_failed"}
REASONS = {
    "timeout",
    "plugin_exception",
    "invalid_output",
    "worker_exit",
    "worker_startup",
    "cleanup_failed",
}

# Run inside the network-isolated container so the released ASGI service handles actual HTTP.
PROBE = """
import http.client, json, sys, time
prompt = json.load(sys.stdin).get('prompt')
request = {'messages': [{'role': 'user', 'content': prompt}]}
conn = http.client.HTTPConnection('127.0.0.1', 8000, timeout=7)
try:
    started = time.perf_counter()
    if prompt is None:
        conn.request('GET', '/health')
    else:
        conn.request('POST', '/v1/chat/completions', json.dumps(request), {'Content-Type': 'application/json'})
    response = conn.getresponse()
    body = json.load(response)
    elapsed_ms = round((time.perf_counter() - started) * 1000, 1)
    print(json.dumps({'status': response.status, 'body': body, 'id': response.getheader('X-Request-ID'),
                      'elapsed_ms': elapsed_ms}))
finally:
    conn.close()
"""


@dataclass(frozen=True)
class Policy:
    key: str
    title: str
    description: str
    source_file: str | None = None

    @property
    def file(self) -> Path:
        return ROOT / "policies" / f"{self.key}.json"

    def metadata(self, config_file: Path | None = None) -> dict[str, Any]:
        path = self.file if config_file is None else config_file
        config_bytes = path.read_bytes()
        config = json.loads(config_bytes)
        digest = hashlib.sha256(config_bytes)
        if self.source_file:
            digest.update((path.parent / self.source_file).read_bytes())
        return {
            "key": self.key,
            "name": self.title,
            "description": self.description,
            "digest": digest.hexdigest()[:10],
            "plugins": [path.rsplit(".", 1)[1] for path in config["plugins"]],
        }


POLICIES = {
    "baseline": Policy("baseline", "Baseline", "Metadata and uppercase formatting"),
    "ticket-mask": Policy(
        "ticket-mask", "Ticket masking", "Mask a demo ticket before forwarding", "ticket_mask.py"
    ),
    "slow-hook": Policy(
        "slow-hook", "Timeout drill", "A controlled slow request hook in an isolated instance"
    ),
}

SUPPORT_POLICIES = {
    policy.key: policy
    for policy in (
        Policy(
            "support-ticket-v2",
            "v2 · Mask ticket and order IDs",
            "Hide both identifiers and stop internal-only tickets.",
            "ticket_mask.py",
        ),
        Policy(
            "support-ticket-v1",
            "v1 · Mask ticket IDs",
            "Hide the ticket ID, keep the order ID and stop internal-only tickets.",
            "ticket_mask.py",
        ),
        Policy(
            "support-ticket-regression",
            "Broken candidate · Ticket mask missing",
            "See how the tests catch a candidate that lets the ticket ID through.",
            "ticket_mask.py",
        ),
    )
}
SUPPORT_SAMPLE = "Summarize DEMO-TICKET-1042 about ORDER-4096."


def docker(*command: str, payload: str | None = None, timeout: float = 15) -> str:
    return subprocess.run(
        ["docker", *command],
        input=payload,
        text=True,
        capture_output=True,
        check=True,
        timeout=timeout,
    ).stdout


def docker_endpoint() -> str:
    host = os.environ.get("DOCKER_HOST")
    if host and not os.environ.get("DOCKER_CONTEXT"):
        return host
    context = docker("context", "show").strip()
    return docker("context", "inspect", context, "--format", "{{.Endpoints.docker.Host}}").strip()


def inside(container: str, prompt: str | None = None) -> dict[str, Any]:
    return json.loads(
        docker(
            "exec",
            "-i",
            container,
            "python",
            "-I",
            "-c",
            PROBE,
            payload=json.dumps({"prompt": prompt}),
        )
    )


def start_gateway(image_id: str, name: str, config_file: Path) -> str:
    return docker(
        "run",
        "-d",
        "--rm",
        "--pull=never",
        "--name",
        name,
        "--network",
        "none",
        "--init",
        "--read-only",
        "--tmpfs",
        "/tmp:rw,size=32m",
        "--cap-drop",
        "ALL",
        "--memory",
        "256m",
        "--pids-limit",
        "64",
        "--security-opt",
        "no-new-privileges",
        "--mount",
        f"type=bind,src={config_file.parent},dst=/demo-policy,readonly",
        "-e",
        "GATEWAY_ANALYTICS_ENABLED=0",
        "-e",
        "GATEWAY_OBSERVABILITY_ENABLED=0",
        "-e",
        f"GATEWAY_CONFIG=/demo-policy/{config_file.name}",
        image_id,
        "serve",
        "--host",
        "127.0.0.1",
        "--port",
        "8000",
        "--provider",
        "fake",
    ).strip()


def wait_for_gateway(container: str) -> None:
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        try:
            if inside(container)["status"] == 200:
                return
        except (subprocess.SubprocessError, ValueError):
            try:
                running = docker(
                    "inspect", "--format", "{{.State.Running}}", container, timeout=3
                ).strip()
            except subprocess.CalledProcessError:
                running = "false"
            if running != "true":
                raise RuntimeError("A candidate gateway stopped during startup.") from None
        time.sleep(0.2)
    raise RuntimeError(
        "The test gateway did not become healthy. Check Docker and the policy files."
    )


def stop_gateways(*containers: str) -> None:
    if containers:
        try:
            docker("stop", "-t", "1", *containers)
        except (OSError, subprocess.SubprocessError):
            print("Check docker ps for any remaining llmgw-console containers.", file=sys.stderr)


@contextmanager
def runtime() -> Iterator[tuple[dict[str, str], str]]:
    if not shutil.which("docker"):
        raise RuntimeError("Install and start Docker to run the console.")
    if not docker_endpoint().startswith("unix://"):
        raise RuntimeError("Select a local Docker context that uses a Unix socket.")
    try:
        image = json.loads(docker("image", "inspect", IMAGE))[0]
    except subprocess.CalledProcessError:
        raise RuntimeError(
            "Load the public llmgw:0.7.0 image using the command in README.md."
        ) from None
    labels = image["Config"].get("Labels") or {}
    if labels.get("org.opencontainers.image.revision") != SOURCE:
        raise RuntimeError(
            "The installed image has a different source revision. Reload the reviewed image."
        )

    session = uuid4().hex[:10]
    containers = {}
    try:
        for policy in POLICIES.values():
            containers[policy.key] = start_gateway(
                image["Id"], f"llmgw-console-{session}-{policy.key}", policy.file
            )
        for container in containers.values():
            wait_for_gateway(container)
        yield containers, image["Id"]
    finally:
        stop_gateways(*containers.values())


BASELINE_REVISION = Revision(
    (), (TestCase("Plugin preview smoke check.", "exact", "fake: PLUGIN PREVIEW SMOKE CHECK.", ""),)
)


@dataclass(frozen=True)
class ReviewedFolderChange:
    token: str
    operation: str
    target: Revision


class FolderPreview:
    def __init__(self, folder: Path, image_id: str) -> None:
        self.folder = folder
        self.image_id = image_id
        self.active = BASELINE_REVISION
        self.previous: Revision | None = None
        self.container: str | None = None
        self.pending: tuple[str, Revision] | None = None
        self.review: ReviewedFolderChange | None = None
        self.generation = 0
        self.resources = ExitStack()

    def snapshot(self) -> dict[str, Any]:
        return {
            "path": str(self.folder),
            "active": self.active.metadata(),
            "previous": self.previous.metadata() if self.previous is not None else None,
            "generation": self.generation,
            "test_id": self.pending[0] if self.pending else None,
            "max_cases": MAX_CASES,
        }

    def close(self) -> None:
        self.resources.close()

    def _read_folder(self) -> tuple[DropIn, ...]:
        try:
            return read_folder(self.folder)
        except OSError:
            raise ValueError(
                "The folder could not be read. Check its path and permissions."
            ) from None

    def _start(self, revision: Revision, resources: ExitStack) -> str:
        private_root = Path(
            resources.enter_context(tempfile.TemporaryDirectory(prefix="llmgw-plugin-preview-"))
        )
        directory = private_root / "plugins"
        directory.mkdir()
        config = write_candidate(directory, revision)
        name = f"llmgw-console-{uuid4().hex[:10]}-drop-in"
        container = start_gateway(self.image_id, name, config)
        resources.callback(stop_gateways, container)
        try:
            wait_for_gateway(container)
        except RuntimeError as error:
            files = ", ".join(plugin.filename for plugin in revision.plugins) or "the baseline"
            raise RuntimeError(
                f"Gateway startup failed with {files}. Check plugin imports and constructors."
            ) from error
        return container

    def test(self, raw_cases: Any) -> dict[str, Any]:
        self.pending = self.review = None
        plugins = self._read_folder()
        revision = Revision(plugins, read_cases(raw_cases, plugins))
        with ExitStack() as candidate:
            results = exercise_cases(self._start(revision, candidate), revision)
        passed = all(result["passed"] for result in results)
        if passed:
            self.pending = (uuid4().hex, revision)
        return {
            "candidate": revision.metadata(),
            "results": results,
            "passed": passed,
            "test_id": self.pending[0] if self.pending else None,
        }

    def _check_files(self, target: Revision) -> None:
        try:
            if self._read_folder() != target.plugins:
                raise ValueError(
                    "The plugin folder changed. Run the tests on the new files before activating."
                )
        except ValueError:
            self.pending = self.review = None
            raise

    def plan(self, operation: Any, generation: Any, test_id: Any) -> dict[str, Any]:
        if type(generation) is not int or generation != self.generation:
            raise ValueError(
                "The active revision changed. Review the current revisions and try again."
            )
        if operation == "rollback" and self.previous is not None:
            target = self.previous
        elif operation == "activate" and self.pending and self.pending[0] == test_id:
            target = self.pending[1]
            self._check_files(target)
            if target.plugins == self.active.plugins:
                raise ValueError(
                    "This revision is already active. Change the folder files and test the new revision."
                )
        else:
            raise ValueError(
                "Run passing tests on a candidate or choose an available previous revision."
            )
        self.review = ReviewedFolderChange(uuid4().hex, operation, target)
        return {
            "token": self.review.token,
            "operation": operation,
            "before": self.active.metadata(),
            "after": target.metadata(),
            "changes": file_changes(self.active, target),
            "checks": [case.expectation() for case in target.cases],
        }

    def apply(self, token: Any) -> dict[str, Any]:
        review = self.review
        if review is None or token != review.token:
            raise ValueError("Review the current changes before applying them.")
        self.review = None
        target = review.target
        if review.operation == "activate":
            self._check_files(target)
        with ExitStack() as candidate:
            container = self._start(target, candidate)
            results = exercise_cases(container, target)
            failed = [str(index) for index, result in enumerate(results, 1) if not result["passed"]]
            if failed:
                raise RuntimeError(
                    f"Replacement checks failed for test numbers {', '.join(failed)}."
                )
            retired = self.resources
            self.resources = candidate.pop_all()
            self.previous, self.active = self.active, target
            self.container = container
            self.generation += 1
            self.pending = None
            retired.close()
        return self.snapshot()


def collect_hooks(
    container: str, request_id: str | None, plugin_names: Collection[str]
) -> list[dict[str, Any]]:
    if not REQUEST_ID.fullmatch(request_id or ""):
        return []
    status = subprocess.run(
        ["docker", "logs", "--tail", "80", container],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=True,
        timeout=8,
    )
    events = []
    for line in status.stdout.splitlines():
        if not line.startswith("{"):
            continue
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if (
            event.get("schema_version") != 1
            or event.get("request_id") != request_id
            or event.get("plugin") not in plugin_names
            or event.get("stage") not in STAGE
            or event.get("event") not in EVENTS
        ):
            continue
        elapsed = event.get("elapsed_ms")
        if type(elapsed) not in (int, float) or not math.isfinite(elapsed) or elapsed < 0:
            continue
        events.append(
            {
                "plugin": event["plugin"],
                "stage": event["stage"],
                "event": event["event"],
                "elapsed_ms": elapsed,
                "reason": event.get("reason") if event.get("reason") in REASONS else None,
            }
        )
    return events


def ticket_case(
    name: str,
    result: dict[str, Any],
    expected_output: str,
    expected_status: int = 200,
    blocked: bool = False,
) -> dict[str, Any]:
    request_id = result["id"]
    reply = reply_text(result["body"])
    actual = f"HTTP {result['status']} · {reply or 'No reply'}"
    if expected_status == 500:
        matches = blocked
        if blocked:
            actual += " · request hook failure recorded"
    else:
        matches = result["body"].get("provider") == "fake" and reply == expected_output
    return {
        "name": name,
        "passed": bool(REQUEST_ID.fullmatch(request_id or ""))
        and result["status"] == expected_status
        and matches,
        "expected": f"HTTP {expected_status} · {expected_output}",
        "actual": actual,
        "request_id": request_id,
    }


def reply_text(body: dict[str, Any]) -> str | None:
    if body.get("choices"):
        text = body["choices"][0]["message"]["content"]
    else:
        text = body.get("detail")
    return text if isinstance(text, str) else None


def exercise_cases(container: str, revision: Revision) -> list[dict[str, Any]]:
    rows = []
    for case in revision.cases:
        result = inside(container, case.prompt)
        body = result["body"]
        request_id = result["id"]
        actual = reply_text(body)
        if case.mode == "blocked":
            hooks = collect_hooks(container, request_id, (case.expect,))
            matched = result["status"] == 500 and blocked_by(hooks, case.expect)
        elif result["status"] == 200 and body.get("provider") == "fake" and actual is not None:
            if case.mode == "exact":
                matched = actual == case.expect
            else:
                matched = case.expect in actual and (not case.omit or case.omit not in actual)
        else:
            matched = False
        observed = actual if actual is not None else "No reply"
        if len(observed) > 800:
            observed = observed[:800] + "… (reply shortened)"
        rows.append(
            {
                "passed": bool(REQUEST_ID.fullmatch(request_id or "")) and matched,
                "expected": case.expectation(),
                "actual": f"HTTP {result['status']} · {observed}",
                "request_id": request_id,
            }
        )
    return rows


def blocked_by(hooks: list[dict[str, Any]], class_name: str) -> bool:
    return any(
        hook["plugin"] == class_name
        and hook["stage"] == "request"
        and hook["event"] == "failed"
        and hook["reason"] == "plugin_exception"
        for hook in hooks
    )


class SupportPolicyWorkflow:
    """Test fixed demo revisions and switch a single active local gateway."""

    def __init__(self, image_id: str, snapshot_root: Path) -> None:
        self.image_id = image_id
        self.configs: dict[str, Path] = {}
        self.revisions: dict[str, dict[str, Any]] = {}
        source = ROOT / "policies" / "ticket_mask.py"
        source_bytes = source.read_bytes()
        for key, policy in SUPPORT_POLICIES.items():
            folder = snapshot_root / key
            folder.mkdir()
            folder.chmod(0o755)  # The released image runs as a non-root user.
            config = folder / policy.file.name
            captured = folder / source.name
            shutil.copyfile(policy.file, config).chmod(0o644)
            captured.write_bytes(source_bytes)
            captured.chmod(0o644)
            self.configs[key] = config
            self.revisions[key] = policy.metadata(config)
        self.active = "support-ticket-v1"
        self.previous: str | None = None
        self.latest: dict[str, Any] | None = None
        self.review: tuple[str, str] | None = None
        with ExitStack() as initial:
            self.container = self._checked_start(self.active, initial)
            self.gateway = initial.pop_all()

    def snapshot(self) -> dict[str, Any]:
        return {
            "revisions": self.revisions,
            "active": self.active,
            "previous": self.previous,
            "latest": self.latest,
            "sample": SUPPORT_SAMPLE,
        }

    def close(self) -> None:
        self.gateway.close()

    def _start(self, key: str, resources: ExitStack) -> str:
        name = f"llmgw-console-{uuid4().hex[:10]}-{key}"
        container = start_gateway(self.image_id, name, self.configs[key])
        resources.callback(stop_gateways, container)
        wait_for_gateway(container)
        return container

    def _evaluate(self, key: str, container: str) -> dict[str, Any]:
        metadata = self.revisions[key]
        order = "ORDER-4096" if key == "support-ticket-v1" else "[ORDER MASKED]"
        normal = inside(container, "Delivery arrived late.")
        private = inside(container, SUPPORT_SAMPLE)
        denied = inside(container, "Summarize a DEMO-INTERNAL-ONLY ticket.")
        hooks = collect_hooks(container, denied["id"], metadata["plugins"])
        blocked = blocked_by(hooks, "InternalTicketGuard")
        cases = [
            ticket_case("Ordinary ticket passes", normal, "fake: DELIVERY ARRIVED LATE."),
            ticket_case(
                "Required IDs are masked",
                private,
                f"fake: SUMMARIZE [TICKET MASKED] ABOUT {order}.",
            ),
            ticket_case(
                "Internal-only ticket is blocked",
                denied,
                "InternalTicketGuard stops the request hook",
                expected_status=500,
                blocked=blocked,
            ),
        ]
        return {
            "key": key,
            "digest": metadata["digest"],
            "passed": all(case["passed"] for case in cases),
            "cases": cases,
        }

    def test(self, key: Any) -> dict[str, Any]:
        if not isinstance(key, str) or key not in self.configs:
            raise ValueError("Choose a support-ticket revision to test.")
        self.latest = None
        self.review = None
        with ExitStack() as candidate:
            self.latest = self._evaluate(key, self._start(key, candidate))
        return self.latest

    def _checked_start(self, key: str, resources: ExitStack) -> str:
        container = self._start(key, resources)
        result = self._evaluate(key, container)
        failed = [case["name"] for case in result["cases"] if not case["passed"]]
        if failed:
            raise RuntimeError(
                f"{self.revisions[key]['name']} did not pass startup checks ({', '.join(failed)})."
            )
        return container

    def _switch(self, key: str) -> None:
        with ExitStack() as candidate:
            container = self._checked_start(key, candidate)
            retired_gateway = self.gateway
            self.gateway = candidate.pop_all()
            self.previous, self.active, self.container = self.active, key, container
            retired_gateway.close()

    def plan(self, operation: Any, key: Any, expected_active: Any) -> dict[str, Any]:
        if expected_active != self.active:
            raise ValueError(
                "The active revision changed. Check the current revision and try again."
            )
        if operation == "rollback" and self.previous and key == self.previous:
            target = self.previous
        elif (
            operation == "activate"
            and self.latest
            and self.latest["passed"]
            and self.latest["key"] == key
        ):
            target = key
        else:
            raise ValueError("This candidate must pass all checks before activation.")
        if target == self.active:
            raise ValueError("This revision is already active.")
        before, after = self.revisions[self.active], self.revisions[target]
        changes = [
            {"kind": "Added", "name": name}
            for name in after["plugins"]
            if name not in before["plugins"]
        ]
        changes.extend(
            {"kind": "Removed", "name": name}
            for name in before["plugins"]
            if name not in after["plugins"]
        )
        self.review = (uuid4().hex, target)
        return {
            "token": self.review[0],
            "operation": operation,
            "before": before,
            "after": after,
            "changes": changes,
            "checks": [
                "Normal ticket passes",
                "Required IDs are masked",
                "Internal-only ticket stops",
            ],
        }

    def apply(self, token: Any) -> dict[str, Any]:
        if not self.review or token != self.review[0]:
            raise ValueError("Review the current changes before applying them.")
        target = self.review[1]
        self.review = None
        self._switch(target)
        return {"active": self.revisions[self.active]["name"]}


class Demo:
    def __init__(
        self,
        containers: dict[str, str],
        folder_preview: FolderPreview,
        support: SupportPolicyWorkflow,
    ) -> None:
        self.containers = containers.copy()
        self.folder_preview = folder_preview
        self.support = support
        self.policies = {key: policy.metadata() for key, policy in POLICIES.items()}
        self.history: deque[dict[str, Any]] = deque(maxlen=HISTORY_LIMIT)
        self.lock = threading.Lock()

    def close(self) -> None:
        with self.lock:
            self.folder_preview.close()
            self.support.close()

    def state(self) -> dict[str, Any]:
        with self.lock:
            return {
                "source": SOURCE,
                "release": "v0.7.0",
                "provider": "fake",
                "policies": self.policies.copy(),
                "requests": list(self.history),
                "history_limit": HISTORY_LIMIT,
                "plugin_folder": self.folder_preview.snapshot(),
                "support_policy": self.support.snapshot(),
            }

    def chat(self, policy: str, prompt: str) -> dict[str, Any]:
        if policy == "support-active":
            metadata = self.support.revisions[self.support.active]
            container = self.support.container
        else:
            metadata = self.policies[policy]
            container = self.containers[policy]
        result = inside(container, prompt)
        request_id = result["id"]
        hooks = collect_hooks(container, request_id, metadata["plugins"])
        entry = {
            "time": datetime.now(UTC).isoformat(),
            "id": request_id,
            "policy": metadata["key"],
            "name": metadata["name"],
            "digest": metadata["digest"],
            "status": result["status"],
            "elapsed_ms": result["elapsed_ms"],
            "hooks": hooks,
        }
        self.history.appendleft(entry)
        return {**entry, "response": result["body"]}

    def run(self, action: str, payload: dict[str, Any]) -> dict[str, Any]:
        # Gateway actions are serialized in this presenter console, including the paired comparison.
        with self.lock:
            if action == "test-policy":
                return self.support.test(payload.get("key"))
            if action == "review-policy":
                return self.support.plan(
                    payload.get("operation"), payload.get("key"), payload.get("active")
                )
            if action == "apply-policy":
                return self.support.apply(payload.get("token"))
            if action == "sample-policy":
                return {"run": self.chat("support-active", SUPPORT_SAMPLE)}
            if action == "test-plugins":
                return self.folder_preview.test(payload.get("cases"))
            if action == "review-plugins":
                return self.folder_preview.plan(
                    payload.get("operation"), payload.get("generation"), payload.get("test_id")
                )
            if action == "apply-plugins":
                result = self.folder_preview.apply(payload.get("token"))
                container = self.folder_preview.container
                if self.folder_preview.active.plugins and container is not None:
                    self.containers["drop-in"] = container
                    self.policies["drop-in"] = result["active"]
                else:
                    self.containers.pop("drop-in", None)
                    self.policies.pop("drop-in", None)
                return result
            if action == "drill":
                failure = self.chat("slow-hook", "sleep")
                health = inside(self.containers["slow-hook"])["status"]
                recovery = self.chat("slow-hook", "hello")
                return {"runs": [failure, recovery], "health": health}

            prompt = payload.get("prompt")
            policy = payload.get("policy")
            if action == "compare" and policy != "drop-in":
                policy = "ticket-mask"
            if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 500:
                raise ValueError("Enter 1–500 characters of sample text.")
            if not isinstance(policy, str) or policy not in self.policies or policy == "slow-hook":
                raise ValueError("Choose a loaded policy.")
            sequence = ("baseline", policy) if action == "compare" else (policy,)
            return {"runs": [self.chat(key, prompt) for key in sequence]}


def create_handler(demo: Demo, port: int) -> type[BaseHTTPRequestHandler]:
    allowed_hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_args: str) -> None:
            return

        def reply(
            self, status: int, content: bytes, mime: str = "application/json; charset=utf-8"
        ) -> None:
            self.send_response(status)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'",
            )
            self.end_headers()
            self.wfile.write(content)

        def respond(self, status: int, value: dict[str, Any]) -> None:
            self.reply(status, json.dumps(value, allow_nan=False).encode())

        def local(self) -> bool:
            host = self.headers.get("Host")
            origin = self.headers.get("Origin")
            return host in allowed_hosts and (not origin or origin == f"http://{host}")

        def do_GET(self) -> None:
            if not self.local():
                self.respond(403, {"error": "Open the console from its local address."})
            elif self.path == "/api/state":
                self.respond(200, demo.state())
            elif self.path in APP_ROUTES:
                path, mime = APP_ROUTES[self.path]
                self.reply(200, (ROOT / "web" / path).read_bytes(), mime)
            elif self.path == "/favicon.ico":
                self.reply(204, b"", "image/x-icon")
            else:
                self.respond(404, {"error": "This page is unavailable."})

        def do_POST(self) -> None:
            if not self.local() or self.headers.get("X-Gateway-Console") != "demo":
                self.respond(403, {"error": "Run the demo from the local console."})
                return
            action = self.path.removeprefix("/api/") if self.path.startswith("/api/") else ""
            if action not in API_ACTIONS:
                self.respond(404, {"error": "Unknown demo action."})
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                limit = 65536 if action == "test-plugins" else 4096
                if not 0 < length <= limit or self.headers.get_content_type() != "application/json":
                    raise ValueError("Send a small JSON request.")
                payload = json.loads(self.rfile.read(length))
                if not isinstance(payload, dict):
                    raise ValueError("Send a small JSON object.")
            except (ValueError, UnicodeError):
                self.respond(400, {"error": "Send a small JSON object."})
                return
            try:
                result = demo.run(action, payload)
            except RuntimeError as error:
                self.respond(503, {"error": str(error)})
                return
            except (subprocess.SubprocessError, KeyError, OSError) as error:
                print(f"Local gateway check failed ({type(error).__name__}).", file=sys.stderr)
                self.respond(
                    503, {"error": "The local gateway did not respond. Check Docker and retry."}
                )
                return
            except ValueError as error:
                self.respond(400, {"error": str(error)})
                return
            self.respond(200, result)

    return Handler


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8787, help="Browser port on 127.0.0.1")
    parser.add_argument(
        "--plugin-dir",
        type=Path,
        default=ROOT / "drop-in-plugins",
        help="Folder for trusted Python plugins",
    )
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error("Choose a port between 1024 and 65535.")
    folder = args.plugin_dir.expanduser().resolve()
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    print("Starting the isolated fake-provider gateway instances…", flush=True)
    with runtime() as (containers, image_id), ExitStack() as resources:
        snapshots = Path(
            resources.enter_context(tempfile.TemporaryDirectory(prefix="llmgw-support-"))
        )
        demo = Demo(
            containers, FolderPreview(folder, image_id), SupportPolicyWorkflow(image_id, snapshots)
        )
        resources.callback(demo.close)
        with ThreadingHTTPServer(
            ("127.0.0.1", args.port), create_handler(demo, args.port)
        ) as server:
            print(
                f"Gateway Console ready at http://127.0.0.1:{args.port}  (Ctrl+C to stop)",
                flush=True,
            )
            server.serve_forever()


def stop_console(_signum: int, _frame: FrameType | None) -> None:
    raise KeyboardInterrupt


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, stop_console)
    try:
        main()
    except KeyboardInterrupt:
        print("Customer console stopped.")
    except (RuntimeError, OSError, subprocess.SubprocessError) as error:
        print(f"Cannot start the console. {error}", file=sys.stderr)
        sys.exit(1)
