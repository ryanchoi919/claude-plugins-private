"""The optional sections must not change projects that do not use them."""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
SKILLS = ROOT / "skills"
GATES = {"idea-refine": "idea", "outline": "outline", "asset-metadata": "metadata", "draft-write": "draft",
         "image-generate": "images", "thumbnail-copy": "thumbnail"}


def text(name):
    return (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")


def test_default_order_and_seven_gates():
    rows = re.findall(r"^\| (\d+) \| `([\w-]+)`.*?\| (.+) \|$", text("write-post"), re.M)
    assert [name for _, name, _ in rows[1:]] == [
        "trend-retrieve", "serp-analyze", "idea-refine", "fact-enrich", "outline", "asset-metadata",
        "draft-write", "image-generate", "thumbnail-copy", "seo-vet"]
    assert sum("**yes" in gate for _, _, gate in rows[1:]) == 7
    assert "If none is present, ignore this part" in text("write-post")


@pytest.mark.parametrize("skill,gate", GATES.items())
def test_gate_override_is_conditional(skill, gate):
    body = text(skill)
    assert f"**Approval Gates** section and `{gate}` is not listed" in body
    assert "Without that section, the approval below always applies." in body
    assert "wait for explicit approval" in body


def test_gate_names_match_constitution_template():
    names = re.search(r"Stop at: \[<any of: (.+?)>\]", text("constitution"))[1].split(", ")
    listed = re.findall(r"`([\w-]+)`", re.search(r"Names: (.+?)\. A skipped", text("write-post"))[1])
    assert names == listed and set(GATES.values()) <= set(names)


@pytest.mark.parametrize("path", sorted(SKILLS.glob("*/SKILL.md")), ids=lambda p: p.parent.name)
def test_frontmatter_name_matches_folder(path):
    assert re.match(rf"---\nname: {path.parent.name}\ndescription: .+\n---\n", path.read_text(encoding="utf-8"))
