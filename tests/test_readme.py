from __future__ import annotations

import sys
from datetime import datetime, timezone
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from resume.core import load_catalog
from resume.portfolio import rank_projects, repo_from_node, snapshot
from resume.readme import render_readme


def repo(name: str, *, description="", language=None, topics=(), homepage=None, stars=0) -> dict:
    """Build a project through the same mapping used for GitHub API responses."""
    return repo_from_node({
        "name": name, "nameWithOwner": f"owner/{name}", "owner": {"login": "owner"},
        "url": f"https://github.com/owner/{name}", "description": description,
        "homepageUrl": homepage, "stargazerCount": stars,
        "pushedAt": "2026-01-01T00:00:00Z", "updatedAt": "2026-01-01T00:00:00Z",
        "primaryLanguage": {"name": language} if language else None,
        "repositoryTopics": {"nodes": [{"topic": {"name": t}} for t in ("portfolio", *topics)]},
    })


def render_projects(projects: list[dict]) -> str:
    data = snapshot(projects, "portfolio", 2, "2026-01-01T00:00:00Z")
    with tempfile.TemporaryDirectory() as directory:
        output = Path(directory) / "README.md"
        with patch("resume.readme.load_portfolio", return_value=data):
            render_readme(out_path=output)
        return output.read_text()


class ReadmeTests(unittest.TestCase):
    def test_last_synced_uses_readme_generation_time_in_utc(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "README.md"
            with patch("resume.readme.datetime") as clock:
                clock.now.return_value = datetime(2026, 10, 17, 18, 42, tzinfo=timezone.utc)
                render_readme(out_path=output)
            clock.now.assert_called_once_with(timezone.utc)
            self.assertIn("Last synced: 2026-10-17 18:42 UTC", output.read_text())

    def test_json_metadata_controls_copy_resume_links_and_display_limits(self) -> None:
        catalog = load_catalog()
        catalog["readme"].update(
            tagline=["Custom focus"], summary="Custom introduction.",
            availability="Custom availability.", contactLabel="Contact me",
            featuredProjectLimit=1, experienceHighlightLimit=1,
            resumeProfiles=[{"profile": "backend", "label": "Backend résumé"}],
        )
        catalog["profiles"]["backend"]["slug"] = "backend-review"
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "README.md"
            with patch("resume.readme.load_catalog", return_value=catalog):
                render_readme(out_path=output)
            text = output.read_text()
        for expected in (
            "Custom focus", "Custom introduction.", "Custom availability.",
            "[Contact me]", "[Backend résumé](resume/carlos-ferreyra-backend-review.pdf)",
        ):
            self.assertIn(expected, text)
        self.assertEqual(text.count("\n### ["), 1)
        self.assertNotIn("Mapped manual processes", text)
        self.assertNotIn("Rust & Python · CLIs", text)

    def test_ranking_prefers_tooling_then_rust_and_falls_back_to_snapshot_order(self) -> None:
        projects = [
            repo("popular-site", stars=99), repo("rust-game", language="Rust"),
            repo("py-tool", language="Python", topics=["developer-tools"]),
            repo("wip-tool", language="Rust", topics=["cli", "wip"]),
            repo("rust-tool", language="Rust", description="A CLI for things"),
        ]
        self.assertEqual(
            [p["name"] for p in rank_projects(projects)],
            ["rust-tool", "py-tool", "wip-tool", "rust-game", "popular-site"],
        )
        plain = [repo("first"), repo("second")]
        self.assertEqual(rank_projects(plain), plain)

    def test_repository_metadata_and_membership_propagate_to_readme(self) -> None:
        others = [repo(f"tool-{n}", language="Rust", topics=["cli"], stars=5) for n in range(3)]
        before = render_projects([*others, repo("changing", description="Old text")])
        after = render_projects([*others, repo(
            "changing", description="New text", language="Rust", topics=["cli"],
            homepage="https://example.com/new", stars=9,
        )])
        self.assertIn("- [**changing**](https://github.com/owner/changing) — Old text", before)
        self.assertNotIn("### [changing]", before)
        self.assertIn(
            "### [changing](https://github.com/owner/changing)\n\nNew text\n\n"
            "**Rust** · `cli` · [Source](https://github.com/owner/changing)"
            " · [Website](https://example.com/new)\n\n",
            after,
        )
        self.assertNotIn("Old text", after)
        self.assertNotIn("changing", render_projects(others))

    def test_missing_project_metadata_and_empty_portfolio_render_cleanly(self) -> None:
        text = render_projects([repo("bare")])
        self.assertIn(
            "### [bare](https://github.com/owner/bare)\n\n"
            "[Source](https://github.com/owner/bare)\n\n", text,
        )
        self.assertNotIn("More projects", text)
        empty = render_projects([])
        self.assertNotIn("Featured projects", empty)
        self.assertNotIn("Currently building", empty)


if __name__ == "__main__":
    unittest.main()
