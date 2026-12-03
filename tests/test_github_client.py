from __future__ import annotations

import base64
import json
from pathlib import Path
from typing import Any

from skillscout.github_client import GitHubSkillClient
from skillscout.models import ProjectProfile


def _b64(text: str) -> str:
    return base64.b64encode(text.encode("utf-8")).decode("ascii")


def test_github_client_discover_and_download_bundle(tmp_path: Path, monkeypatch) -> None:
    skill_md = "---\nname: nextjs-pro\ndescription: Next.js app router guide.\n---\n# Next.js\n"
    ref_md = "# Reference\nUse server components.\n"

    responses: dict[str, Any] = {
        "/repos/demo/skills": {
            "default_branch": "main",
            "stargazers_count": 350,
            "updated_at": "2026-11-01T00:00:00Z",
            "license": {"spdx_id": "MIT"},
            "description": "Demo skills repo",
        },
        "/repos/demo/skills/git/trees/main?recursive=1": {
            "tree": [
                {"path": "skills/nextjs-pro/SKILL.md", "type": "blob", "size": len(skill_md)},
                {"path": "skills/nextjs-pro/references/guide.md", "type": "blob", "size": len(ref_md)},
            ]
        },
        "/repos/demo/skills/commits/main": {"sha": "abc123def456"},
        "/repos/demo/skills/git/trees/abc123def456?recursive=1": {
            "tree": [
                {"path": "skills/nextjs-pro/SKILL.md", "type": "blob", "size": len(skill_md)},
                {"path": "skills/nextjs-pro/references/guide.md", "type": "blob", "size": len(ref_md)},
            ]
        },
        "/repos/demo/skills/contents/skills/nextjs-pro/SKILL.md": {
            "encoding": "base64",
            "size": len(skill_md),
            "content": _b64(skill_md),
        },
        "/repos/demo/skills/contents/skills/nextjs-pro/references/guide.md": {
            "encoding": "base64",
            "size": len(ref_md),
            "content": _b64(ref_md),
        },
        "/search/repositories": {"items": [{"full_name": "demo/skills"}]},
    }

    client = GitHubSkillClient(token="dummy-token", cache_dir=tmp_path / "cache")

    def fake_get_json(url: str, *, use_cache: bool = True) -> Any:
        for suffix, payload in sorted(responses.items(), key=lambda kv: len(kv[0]), reverse=True):
            if suffix in url:
                return payload
        raise AssertionError(f"Unexpected URL: {url}")

    monkeypatch.setattr(client, "_get_json", fake_get_json)

    profile = ProjectProfile(root=tmp_path, languages=["typescript"], frameworks=["nextjs"])
    found = client.discover_for_profile(
        profile,
        curated_repos=("demo/skills",),
        include_github_search=True,
    )
    assert len(found) == 1
    cand = found[0]
    assert cand.name == "nextjs-pro"
    assert cand.has_references is True
    assert cand.license_spdx == "MIT"

    sha, bundle = client.download_skill_bundle(cand)
    assert sha == "abc123def456"
    assert set(bundle.keys()) == {"SKILL.md", "references/guide.md"}


def test_github_client_reads_local_cache(tmp_path: Path) -> None:
    cache_dir = tmp_path / "cache"
    client = GitHubSkillClient(token="", cache_dir=cache_dir, cache_ttl_seconds=3600)
    url = "https://api.github.com/repos/demo/cached"
    cache_file = client._cache_path(url)
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_file.write_text(json.dumps({"cached": True}), encoding="utf-8")

    assert client._get_json(url, use_cache=True) == {"cached": True}
