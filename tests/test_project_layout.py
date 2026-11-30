from pathlib import Path

from repo_standards.plugin_layout import (
    find_skills,
    manifest_problems,
    plugin_roots,
    root_problems,
)

ROOT = Path(__file__).resolve().parents[1]


def test_the_plugin_follows_the_canonical_publisher_layout() -> None:
    assert root_problems(ROOT) == []
    assert [plugin.name for plugin in plugin_roots(ROOT)] == ["python"]
    skills, misplaced = find_skills(ROOT / "plugins/python")
    assert misplaced == []
    assert {skill.kind for skill in skills} == {"conventions"}
    assert {"domain-design", "naming"} <= {skill.name for skill in skills}
    assert manifest_problems(ROOT / "plugins/python", "python", ["conventions"]) == []


def test_the_clients_load_no_session_start_hooks() -> None:
    assert not (ROOT / "hooks").exists()
    assert not (ROOT / "plugins/python/hooks").exists()
    assert not list(ROOT.glob("**/.codex-plugin/hooks.json"))
    assert not (ROOT / "standards/convention").exists()
