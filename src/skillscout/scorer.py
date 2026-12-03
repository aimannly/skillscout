"""Parser frontmatter SKILL.md dan penghitung skor kecocokan terhadap profil proyek."""

from __future__ import annotations

import math
import re
from datetime import datetime, timezone

from skillscout.models import ProjectProfile, SkillCandidate

FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n?", re.DOTALL)


def parse_skill_frontmatter(markdown_text: str) -> dict[str, str]:
    """Mengurai pasangan key: value sederhana dari YAML frontmatter SKILL.md tanpa dependensi luar."""
    match = FRONTMATTER_RE.match(markdown_text.lstrip("\ufeff"))
    if not match:
        return {}

    result: dict[str, str] = {}
    current_key: str | None = None
    for raw_line in match.group(1).splitlines():
        line = raw_line.rstrip()
        if not line or line.lstrip().startswith("#"):
            continue
        if not line[0].isspace() and ":" in line:
            key, _, value = line.partition(":")
            clean_key = key.strip().lower()
            clean_val = value.strip().strip('"').strip("'")
            result[clean_key] = clean_val
            current_key = clean_key
        elif current_key and line[0].isspace():
            extra = line.strip().strip('"').strip("'")
            if extra and not extra.startswith("-"):
                existing = result.get(current_key, "")
                result[current_key] = f"{existing} {extra}".strip()
    return result


def score_candidate(candidate: SkillCandidate, profile: ProjectProfile) -> SkillCandidate:
    """Menghitung skor kecocokan 0..100 berdasarkan stack proyek, popularitas, dan kelengkapan."""
    signals = profile.all_signals()
    searchable = " ".join(
        [
            candidate.name,
            candidate.description,
            candidate.repo,
            candidate.skill_path,
            candidate.skill_md_content[:2000],
        ]
    ).lower()

    matched: list[str] = []
    for sig in sorted(signals):
        # Cocokkan batas kata agar "go" tidak cocok dengan "good"
        if re.search(rf"(?<![a-z0-9]){re.escape(sig)}(?![a-z0-9])", searchable):
            matched.append(sig)

    # 1. Kecocokan stack (maks 55 poin)
    if signals:
        coverage = len(matched) / max(1, min(len(signals), 4))
        stack_score = min(55.0, coverage * 45.0 + (10.0 if matched else 0.0))
    else:
        stack_score = 15.0

    # 2. Kepercayaan sumber & popularitas repo (maks 25 poin)
    source_bonus = 10.0 if candidate.source == "curated" else 0.0
    star_score = min(15.0, math.log10(max(1, candidate.stars) + 1) * 4.5)

    # 3. Kelengkapan struktur skill (maks 10 poin)
    completeness = 4.0 if candidate.description else 0.0
    if candidate.has_references:
        completeness += 3.0
    if candidate.has_scripts:
        completeness += 3.0

    # 4. Keterkinian repo (maks 10 poin)
    recency_score = 5.0
    if candidate.updated_at:
        try:
            dt = datetime.fromisoformat(candidate.updated_at.replace("Z", "+00:00"))
            days_old = max(0, (datetime.now(timezone.utc) - dt).days)
            if days_old <= 90:
                recency_score = 10.0
            elif days_old <= 365:
                recency_score = 7.0
            else:
                recency_score = 3.0
        except ValueError:
            pass

    # Penalti ringan jika sudah terpasang
    installed_penalty = 20.0 if candidate.name.lower() in profile.installed_skills else 0.0

    total = max(
        0.0,
        min(100.0, stack_score + source_bonus + star_score + completeness + recency_score - installed_penalty),
    )
    candidate.score = round(total, 1)
    candidate.matched_signals = matched
    return candidate


def rank_candidates(
    candidates: list[SkillCandidate],
    profile: ProjectProfile,
    *,
    exclude_installed: bool = True,
) -> list[SkillCandidate]:
    """Menilai dan mengurutkan kandidat dari skor tertinggi ke terendah."""
    scored: list[SkillCandidate] = []
    seen_ids: set[str] = set()
    for item in candidates:
        key = item.identifier.lower()
        if key in seen_ids:
            continue
        seen_ids.add(key)
        if exclude_installed and item.name.lower() in profile.installed_skills:
            continue
        scored.append(score_candidate(item, profile))

    scored.sort(key=lambda c: (c.score, c.stars), reverse=True)
    return scored
