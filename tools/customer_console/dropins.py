"""Build a local preview configuration from trusted, single-file plugins."""

import ast
import hashlib
import json
import re
from dataclasses import dataclass, field
from difflib import unified_diff
from itertools import islice
from pathlib import Path
from typing import Any

MAX_PLUGINS = 8
MAX_BYTES = 64 * 1024
MAX_CASES = 5
MAX_TEXT = 500
FILENAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}\.py", re.IGNORECASE)
HOOKS = {"process_request", "process_response"}
BUILTIN_PLUGINS = (
    "gateway.plugins.add_metadata.MetadataPlugin",
    "gateway.plugins.uppercase.UppercasePlugin",
)


@dataclass(frozen=True)
class DropIn:
    filename: str
    class_name: str
    source: bytes = field(repr=False)


@dataclass(frozen=True)
class TestCase:
    prompt: str = field(repr=False)
    mode: str
    expect: str = field(repr=False)
    omit: str = field(repr=False)

    def expectation(self) -> str:
        if self.mode == "blocked":
            return f"HTTP 500 · request hook stopped by {self.expect}"
        if self.mode == "exact":
            return f"HTTP 200 · reply equals {self.expect!r}"
        parts = []
        if self.expect:
            parts.append(f"reply includes {self.expect!r}")
        if self.omit:
            parts.append(f"reply omits {self.omit!r}")
        return "HTTP 200 · " + " and ".join(parts)


@dataclass(frozen=True)
class Revision:
    plugins: tuple[DropIn, ...]
    cases: tuple[TestCase, ...]

    def configuration(self) -> str:
        paths = [BUILTIN_PLUGINS[0]]
        paths.extend(
            f"preview_plugin_{i:02d}.{plugin.class_name}" for i, plugin in enumerate(self.plugins)
        )
        paths.append(BUILTIN_PLUGINS[1])
        return json.dumps({"plugins": paths}, indent=2) + "\n"

    def metadata(self) -> dict[str, Any]:
        config = self.configuration()
        digest = hashlib.sha256(config.encode())
        files = []
        for plugin in self.plugins:
            checksum = hashlib.sha256(plugin.source).hexdigest()
            digest.update(plugin.filename.encode() + b"\0" + bytes.fromhex(checksum))
            files.append(
                {"file": plugin.filename, "class": plugin.class_name, "checksum": checksum[:10]}
            )
        return {
            "key": "drop-in",
            "name": "Folder plugins" if self.plugins else "Baseline",
            "description": "Reviewed files in the active revision"
            if self.plugins
            else "Metadata and uppercase formatting",
            "digest": digest.hexdigest()[:10],
            "plugins": [path.rsplit(".", 1)[1] for path in json.loads(config)["plugins"]],
            "files": files,
        }


def read_folder(folder: Path) -> tuple[DropIn, ...]:
    files = sorted(
        (
            path
            for path in folder.iterdir()
            if path.suffix.lower() == ".py" and not path.name.startswith(".")
        ),
        key=lambda path: (path.name.casefold(), path.name),
    )
    if len(files) > MAX_PLUGINS:
        raise ValueError(f"Use at most {MAX_PLUGINS} Python files in the preview folder.")

    found = []
    names = {path.rsplit(".", 1)[-1] for path in BUILTIN_PLUGINS}
    for path in files:
        if not FILENAME.fullmatch(path.name) or path.is_symlink() or not path.is_file():
            raise ValueError(f"{path.name} must be a regular .py file with a simple filename.")
        with path.open("rb") as stream:
            source = stream.read(MAX_BYTES + 1)
        if len(source) > MAX_BYTES:
            raise ValueError(f"{path.name} exceeds the {MAX_BYTES // 1024} KiB preview limit.")

        try:
            tree = ast.parse(source, filename=path.name)
        except SyntaxError as error:
            line = f" on line {error.lineno}" if error.lineno else ""
            raise ValueError(f"{path.name} has a Python syntax error{line}.") from None

        classes = []
        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                methods = {
                    method.name for method in node.body if isinstance(method, ast.FunctionDef)
                }
                if HOOKS <= methods:
                    classes.append(node.name)
        if len(classes) != 1:
            raise ValueError(
                f"{path.name} must define one class with process_request and process_response methods."
            )
        class_name = classes[0]
        if class_name in names:
            raise ValueError(f"{path.name} uses a class name already in this chain ({class_name}).")
        names.add(class_name)
        found.append(DropIn(path.name, class_name, source))
    return tuple(found)


def write_candidate(directory: Path, revision: Revision) -> Path:
    # Docker's non-root runtime reads this temporary directory through a read-only mount.
    directory.chmod(0o755)
    config = directory / "plugins.json"
    for index, plugin in enumerate(revision.plugins):
        source_path = directory / f"preview_plugin_{index:02d}.py"
        source_path.write_bytes(plugin.source)
        source_path.chmod(0o644)
    config.write_text(revision.configuration(), encoding="utf-8")
    config.chmod(0o644)
    return config


def read_cases(value: Any, plugins: tuple[DropIn, ...]) -> tuple[TestCase, ...]:
    if not isinstance(value, list) or not 1 <= len(value) <= MAX_CASES:
        raise ValueError(f"Enter between 1 and {MAX_CASES} sample tests.")
    cases = []
    names = {plugin.class_name for plugin in plugins}
    for index, fields in enumerate(value, 1):
        if not isinstance(fields, dict):
            raise ValueError(f"Test {index} must contain a sample and an expected result.")
        prompt = fields.get("prompt")
        expect = fields.get("expect", "")
        omit = fields.get("omit", "")
        mode = fields.get("mode")
        if (
            not isinstance(prompt, str)
            or not isinstance(expect, str)
            or not isinstance(omit, str)
            or max(len(prompt), len(expect), len(omit)) > MAX_TEXT
        ):
            raise ValueError(f"Use at most {MAX_TEXT} characters in each field of test {index}.")
        if mode not in ("contains", "exact", "blocked") or (mode != "contains" and omit):
            raise ValueError(f"Choose a valid expected result for test {index}.")
        if not prompt.strip():
            raise ValueError(f"Enter sample input for test {index}.")
        if mode == "blocked" and expect not in names:
            raise ValueError(f"Enter the name of a candidate plugin class for test {index}.")
        if mode == "exact" and not expect:
            raise ValueError(f"Enter the full expected reply for test {index}.")
        if mode == "contains" and not (expect or omit):
            raise ValueError(f"Enter text to include or omit for test {index}.")
        cases.append(TestCase(prompt, mode, expect, omit))
    return tuple(cases)


def file_changes(before: Revision, after: Revision) -> list[dict[str, str]]:
    old_files = {plugin.filename: plugin for plugin in before.plugins}
    new_files = {plugin.filename: plugin for plugin in after.plugins}
    changes = []
    for filename in sorted(old_files.keys() | new_files.keys()):
        old = old_files.get(filename)
        new = new_files.get(filename)
        if old == new:
            continue
        if old is None and new is not None:
            changes.append({"kind": "Added", "name": filename, "detail": new.class_name})
        elif new is None and old is not None:
            changes.append({"kind": "Removed", "name": filename, "detail": old.class_name})
        elif old is not None and new is not None:
            lines = unified_diff(
                old.source.decode("utf-8", errors="backslashreplace").splitlines(),
                new.source.decode("utf-8", errors="backslashreplace").splitlines(),
                fromfile="Active",
                tofile="Target",
                n=2,
                lineterm="",
            )
            excerpt = "\n".join(islice(lines, 81))
            if len(excerpt) > 4000 or len(excerpt.splitlines()) > 80:
                excerpt = excerpt[:4000] + "\n… Diff shortened"
            changes.append(
                {
                    "kind": "Updated",
                    "name": filename,
                    "detail": f"{old.class_name} → {new.class_name}",
                    "diff": excerpt,
                }
            )
    return changes
