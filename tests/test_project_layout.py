import json
from pathlib import Path

from python_standards.project_layout import authored_files

LOADER = "${CLAUDE_PLUGIN_ROOT}/hooks/load_markdown.py"
# Tool and maintainer skills load when invoked. Every other skill is a convention.
ON_REQUEST = {"check-standards", "new-project", "adopting-conventions"}


def test_startup_delivers_every_convention_skill() -> None:
    root = Path(__file__).resolve().parents[1]
    skills = {
        entry.parent.name
        for entry in authored_files(root)
        if entry.parts[0] == "skills" and entry.name == "SKILL.md"
    }
    assert {"domain-design", *ON_REQUEST} <= skills
    manifest = json.loads((root / "hooks/hooks.json").read_text(encoding="utf-8"))
    delivered: list[str] = []
    for group in manifest["hooks"]["SessionStart"]:
        for handler in group["hooks"]:
            delivered.extend(handler["args"][handler["args"].index(LOADER) + 1 :])
    assert sorted(delivered) == sorted(skills - ON_REQUEST)
    assert not (root / "standards/convention").exists()
