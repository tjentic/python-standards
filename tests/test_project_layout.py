import re
from pathlib import Path

from python_standards.project_layout import authored_files


def test_agent_links_to_every_convention_as_a_sibling() -> None:
    root = Path(__file__).resolve().parents[1]
    kind = Path("standards/convention")
    conventions = {
        root / entry
        for entry in authored_files(root)
        if entry.is_relative_to(kind) and entry.suffix == ".md"
    }
    assert root / kind / "domain-design.md" in conventions
    assert {entry.parent for entry in conventions} == {root / kind}

    skill = root / "skills/apply-python-standards/SKILL.md"
    targets = re.findall(r"\]\(([^)\s]+)\)", skill.read_text(encoding="utf-8"))
    linked = {(skill.parent / target).resolve() for target in targets}
    assert {
        entry for entry in linked if entry.is_relative_to(root / kind)
    } == conventions
