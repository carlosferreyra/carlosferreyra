"""Render README.md from a labeled profile in the canonical resume.json."""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from .core import ROOT, load_catalog, resolve_profile
from .github_stats import load_stats
from .pdf import pdf_name

PORTFOLIO = ROOT / "data" / "github-portfolio.json"
LANGUAGE_PREFERENCE = ("Rust", "Python")
TOOLING_TERMS = {
    "automate", "automation", "ci", "cli", "compiler", "devops", "generator", "infrastructure",
    "linter", "runner", "terminal", "tool", "tooling", "tools", "tui",
}
FOCUS_CATEGORIES = ("Languages", "DevOps & Infra", "Cloud", "Databases")
CREDENTIALS_PROFILE = "devops"


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def load_portfolio(path: Path = PORTFOLIO) -> dict:
    if not path.exists():
        return {"workingOn": [], "projects": []}
    return json.loads(path.read_text())


def language_rank(language: str) -> int:
    if language in LANGUAGE_PREFERENCE:
        return LANGUAGE_PREFERENCE.index(language)
    return len(LANGUAGE_PREFERENCE)


def rank_projects(projects: list[dict]) -> list[dict]:
    """Put tooling first, then preferred languages, using only GitHub topics, description, and language.

    Ties, including repos with no matching metadata, keep the snapshot's stars/recency order.
    """
    def key(project: dict) -> tuple[bool, int]:
        text = " ".join([project["description"], *project["tags"]])
        words = set(re.findall(r"[a-z0-9]+", text.lower()))
        return not words & TOOLING_TERMS, language_rank(project["primaryLanguage"])

    return sorted(projects, key=key)


def technical_focus(skills: list[dict]) -> list[dict]:
    by_category = {group["category"]: group["items"] for group in skills}
    return [
        {"category": category, "items": sorted(by_category[category], key=language_rank)}
        for category in FOCUS_CATEGORIES if category in by_category
    ]


def working_on_markdown(repos: list[dict]) -> str:
    if not repos:
        return ""
    links = " & ".join(f"[{repo['name']}]({repo['url']})" for repo in repos)
    return f"- 🔭 Working on: {links}"


def projects_markdown(projects: list[dict]) -> str:
    lines = []
    for project in projects:
        stars = f" · ⭐ {project['stars']}" if "stars" in project else ""
        lines.append(f"- [{project['name']}]({project['url']}) - {project['description']}{stars}")
    return "\n".join(lines)


def render_readme(profile: str = "default", out_path: Path | None = None) -> Path:
    catalog = load_catalog()
    resume = resolve_profile(catalog, profile)
    readme = catalog["readme"]
    resume_links = [
        {"label": item["label"], "path": "resume/" + pdf_name(
            slugify(resume["personalInfo"]["name"]),
            resolve_profile(catalog, item["profile"])["slug"],
        )}
        for item in readme["resumeProfiles"]
    ]
    portfolio = load_portfolio()
    focused = resolve_profile(catalog, CREDENTIALS_PROFILE)["certifications"]
    certifications = resume["certifications"]
    github_stats = load_stats()
    out_path = out_path or ROOT / "README.md"
    env = Environment(
        loader=FileSystemLoader(str(ROOT)), undefined=StrictUndefined,
        keep_trailing_newline=True, trim_blocks=True, lstrip_blocks=True,
    )
    env.filters["slugify"] = slugify
    skills_block = "\n".join(
        f"{(group['category'] + ':'):<24} {', '.join(group['items'])}"
        for group in resume["skills"]
    )
    output = env.get_template("README.md.j2").render(
        info=resume["personalInfo"], github=resume["githubUsername"],
        links={link["id"]: link["url"] for link in resume["links"]},
        skills=resume["skills"], skills_block=skills_block,
        experience=resume["experience"], education=resume["education"],
        featured_certifications=[cert for cert in certifications if cert in focused],
        other_certifications=[cert for cert in certifications if cert not in focused],
        technical_focus=technical_focus(resume["skills"]),
        projects_markdown=projects_markdown(portfolio["projects"]),
        working_on_markdown=working_on_markdown(portfolio["workingOn"]),
        projects=rank_projects(portfolio["projects"]), portfolio_topic=portfolio.get("topic", ""),
        readme=readme, resume_links=resume_links,
        github_stats=github_stats,
        last_updated=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    )
    out_path.write_text(output)
    return out_path
