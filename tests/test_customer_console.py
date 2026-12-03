from contextlib import ExitStack
from pathlib import Path
from typing import Any

import pytest

from tools.customer_console import dropins, serve

MASK = "10_mask.py"
CASES = [
    {"prompt": "Demo ORDER-4096", "mode": "contains", "expect": "[MASKED]", "omit": "ORDER-4096"}
]


def write_plugin(folder: Path, label: str) -> Path:
    plugin = folder / MASK
    plugin.write_text(
        "class MaskPlugin:\n"
        "    def process_request(self, request):\n"
        f"        return dict(request, label={label!r})\n"
        "    def process_response(self, response):\n"
        "        return response\n",
        encoding="utf-8",
    )
    return plugin


@pytest.fixture
def preview(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    preview = serve.FolderPreview(tmp_path, "reviewed-image")
    started: list[dropins.Revision] = []
    retired: list[str] = []

    def start(revision: dropins.Revision, resources: ExitStack) -> str:
        started.append(revision)
        container = f"container-{len(started)}"
        resources.callback(retired.append, container)
        return container

    monkeypatch.setattr(preview, "_start", start)
    monkeypatch.setattr(serve, "exercise_cases", lambda _container, _revision: [{"passed": True}])
    yield preview, started, retired
    preview.close()


def plan_activation(preview: serve.FolderPreview) -> dict[str, Any]:
    result = preview.test(CASES)
    assert result["passed"]
    return preview.plan("activate", preview.generation, result["test_id"])


def test_review_shows_updates_and_rollback_uses_previous_snapshot(preview):
    folder, started, retired = preview
    plugin = write_plugin(folder.folder, "first")

    first = plan_activation(folder)
    assert folder.active == serve.BASELINE_REVISION
    assert first["changes"] == [{"kind": "Added", "name": MASK, "detail": "MaskPlugin"}]
    assert first["after"]["plugins"] == ["MetadataPlugin", "MaskPlugin", "UppercasePlugin"]
    folder.apply(first["token"])
    initial = folder.active
    assert folder.previous == serve.BASELINE_REVISION

    write_plugin(folder.folder, "second")
    update = plan_activation(folder)
    assert folder.active == initial
    assert update["changes"][0]["kind"] == "Updated"
    diff = update["changes"][0]["diff"]
    assert "-        return dict(request, label='first')" in diff
    assert "+        return dict(request, label='second')" in diff
    folder.apply(update["token"])
    plugin.unlink()

    rollback = folder.plan("rollback", folder.generation, None)
    assert rollback["after"]["digest"] == initial.metadata()["digest"]
    with pytest.raises(ValueError, match="Review the current changes"):
        folder.apply(update["token"])
    folder.apply(rollback["token"])
    assert folder.active == started[-1] == initial
    assert folder.container not in retired
    assert len(retired) == len(started) - 1


def test_folder_edit_after_review_requires_fresh_test(preview):
    folder, _, _ = preview
    write_plugin(folder.folder, "tested")
    reviewed = plan_activation(folder)
    write_plugin(folder.folder, "edited")

    with pytest.raises(ValueError, match="plugin folder changed"):
        folder.apply(reviewed["token"])
    assert folder.active == serve.BASELINE_REVISION
    assert folder.pending is None
    assert plan_activation(folder)["after"]["digest"] != reviewed["after"]["digest"]


def test_failed_retest_preserves_active_container(preview, monkeypatch):
    folder, _, retired = preview
    write_plugin(folder.folder, "first")
    folder.apply(plan_activation(folder)["token"])
    original_container = folder.container
    original_revision = folder.active
    write_plugin(folder.folder, "replacement")
    reviewed = plan_activation(folder)

    monkeypatch.setattr(serve, "exercise_cases", lambda _container, _revision: [{"passed": False}])
    with pytest.raises(RuntimeError, match="Replacement checks failed"):
        folder.apply(reviewed["token"])
    assert folder.active == original_revision
    assert folder.container == original_container
    assert original_container not in retired
    assert folder.previous == serve.BASELINE_REVISION

    result = folder.test(CASES)
    assert not result["passed"]
    assert folder.pending is None
    with pytest.raises(ValueError, match="passing tests"):
        folder.plan("activate", folder.generation, reviewed["token"])


@pytest.mark.parametrize(
    "reply, passes", [("fake: [MASKED]", True), ("fake: [MASKED] ORDER-4096", False)]
)
def test_mask_assertions_catch_an_identifier_in_a_successful_reply(monkeypatch, reply, passes):
    cases = dropins.read_cases(CASES, ())
    result = {
        "status": 200,
        "id": "1" * 32,
        "body": {"choices": [{"message": {"content": reply}}], "provider": "fake"},
    }
    monkeypatch.setattr(serve, "inside", lambda *_: result)
    [check] = serve.exercise_cases("test-container", dropins.Revision((), cases))
    assert check["passed"] is passes
    assert check["request_id"] == "1" * 32


@pytest.mark.parametrize(
    "plugin, stage, status, passes",
    [
        ("MaskPlugin", "request", 500, True),
        ("MaskPlugin", "response", 500, False),
        ("AnotherPlugin", "request", 500, False),
        ("MaskPlugin", "request", 504, False),
    ],
)
def test_blocked_assertion_requires_a_named_request_hook(
    monkeypatch, plugin, stage, status, passes
):
    revision = dropins.Revision(
        (), (dropins.TestCase("Private ticket", "blocked", "MaskPlugin", ""),)
    )
    monkeypatch.setattr(serve, "inside", lambda *_: {"status": status, "id": "1" * 32, "body": {}})
    hooks = [{"plugin": plugin, "stage": stage, "event": "failed", "reason": "plugin_exception"}]
    monkeypatch.setattr(serve, "collect_hooks", lambda *_: hooks)
    [check] = serve.exercise_cases("test-container", revision)
    assert check["passed"] is passes


@pytest.mark.parametrize(
    "cases",
    [
        [],
        [*CASES, *CASES, *CASES, *CASES, *CASES, *CASES],
        [
            {"prompt": "Synthetic", "mode": "blocked", "expect": "UnconfiguredPlugin"},
        ],
    ],
)
def test_rejects_empty_oversized_and_unknown_blocking_cases(cases):
    with pytest.raises(ValueError):
        dropins.read_cases(cases, ())
