from __future__ import annotations

from pathlib import Path

from skillscout.models import ProjectProfile, SkillCandidate
from skillscout.scorer import parse_skill_frontmatter, rank_candidates


def test_parse_skill_frontmatter_extracts_name_and_description() -> None:
    md = (
        "---\n"
        "name: fastapi-pro\n"
        'description: "Membantu membangun API FastAPI dan pengujian pytest."\n'
        "---\n"
        "# Body\n"
    )
    fm = parse_skill_frontmatter(md)
    assert fm["name"] == "fastapi-pro"
    assert "FastAPI" in fm["description"]


def test_rank_candidates_prioritizes_matching_stack_and_filters_installed(tmp_path: Path) -> None:
    profile = ProjectProfile(
        root=tmp_path,
        languages=["python"],
        frameworks=["fastapi"],
        tools=["pytest"],
        installed_skills=["already-installed"],
    )
    c_match = SkillCandidate(
        name="fastapi-testing",
        description="Best practices for Python FastAPI and pytest.",
        repo="org/skills",
        skill_path="skills/fastapi-testing",
        stars=500,
        source="curated",
        has_references=True,
    )
    c_unrelated = SkillCandidate(
        name="ruby-rails",
        description="Ruby on Rails deployment guide.",
        repo="other/rails",
        skill_path="skills/rails",
        stars=50,
        source="github",
    )
    c_installed = SkillCandidate(
        name="already-installed",
        description="Python FastAPI helper.",
        repo="org/skills",
        skill_path="skills/already-installed",
        stars=1000,
        source="curated",
    )

    ranked = rank_candidates([c_unrelated, c_match, c_installed], profile, exclude_installed=True)
    assert [c.name for c in ranked] == ["fastapi-testing", "ruby-rails"]
    assert ranked[0].score > ranked[1].score
    assert "fastapi" in ranked[0].matched_signals
