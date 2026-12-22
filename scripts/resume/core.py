"""Load, validate, and resolve labeled profiles from the canonical resume.json."""

from __future__ import annotations

import copy
import json
from functools import lru_cache
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[2]
RESUME = ROOT / "resume.json"
SCHEMA = ROOT / "resume.schema.json"
SECTIONS = (
    "links",
    "skills",
    "experience",
    "education",
    "certifications",
    "projects",
    "languages",
    "interests",
)
NESTED = ("experience", "education")
TARGETS = {"website", "readme", "pdf", "rxresume", "business-card"}


class ResumeValidationError(ValueError):
    pass


def load_catalog(path: Path = RESUME) -> dict:
    return json.loads(path.read_text())


@lru_cache
def schema_validator() -> Draft202012Validator:
    return Draft202012Validator(json.loads(SCHEMA.read_text()))


def schema_errors(catalog: object) -> list[str]:
    return [
        f"{error.json_path}: {error.message}"
        for error in sorted(schema_validator().iter_errors(catalog), key=lambda error: error.json_path)
    ]


def validate(catalog: dict) -> None:
    errors = schema_errors(catalog)
    if not isinstance(catalog, dict):
        raise ResumeValidationError("\n".join(f"- {error}" for error in errors))

    profiles = catalog.get("profiles")
    if not isinstance(profiles, dict) or not profiles:
        errors.append("profiles must be a non-empty object")
        profiles = {}
    if "default" not in profiles:
        errors.append("profiles.default is required")

    slugs: set[str] = set()
    for label, profile in profiles.items():
        if not isinstance(profile, dict):
            errors.append(f"profiles.{label} must be an object")
            continue
        for field in ("slug", "title", "summary", "targets"):
            if field not in profile:
                errors.append(f"profiles.{label}.{field} is required")
        slug = profile.get("slug")
        if slug in slugs:
            errors.append(f"duplicate profile slug: {slug}")
        if isinstance(slug, str):
            slugs.add(slug)
        targets = profile.get("targets", [])
        if not isinstance(targets, list) or any(t not in TARGETS for t in targets):
            errors.append(f"profiles.{label}.targets contains an invalid target")

    declared = set(profiles)
    for section in SECTIONS:
        items = catalog.get(section, [])
        if not isinstance(items, list):
            errors.append(f"{section} must be an array")
            continue
        for index, item in enumerate(items):
            _validate_labels(item, f"{section}[{index}]", declared, errors)
            if section in NESTED:
                highlights = item.get("highlights", []) if isinstance(item, dict) else []
                if not isinstance(highlights, list):
                    errors.append(f"{section}[{index}].highlights must be an array")
                else:
                    for hi, highlight in enumerate(highlights):
                        _validate_labels(
                            highlight, f"{section}[{index}].highlights[{hi}]", declared, errors
                        )

    _validate_unique_link_ids(catalog, declared, errors)

    info = catalog.get("personalInfo")
    if not isinstance(info, dict) or not all(info.get(k) for k in ("name", "email", "location")):
        errors.append("personalInfo requires name, email, and location")
    if errors:
        raise ResumeValidationError("\n".join(f"- {error}" for error in errors))


def _validate_labels(item: object, path: str, declared: set[str], errors: list[str]) -> None:
    if not isinstance(item, dict):
        errors.append(f"{path} must be an object")
        return
    labels = item.get("labels")
    if not isinstance(labels, list) or not labels or not all(isinstance(x, str) for x in labels):
        errors.append(f"{path}.labels must be a non-empty string array")
        return
    unknown = set(labels) - declared
    if unknown:
        errors.append(f"{path}.labels references undeclared profiles: {', '.join(sorted(unknown))}")


def _validate_unique_link_ids(catalog: dict, profiles: set[str], errors: list[str]) -> None:
    links = catalog.get("links", [])
    if not isinstance(links, list):
        return
    for profile in sorted(profiles):
        seen: set[str] = set()
        for index, link in enumerate(links):
            if not isinstance(link, dict) or profile not in link.get("labels", []):
                continue
            link_id = link.get("id")
            if not isinstance(link_id, str):
                continue
            if link_id in seen:
                errors.append(
                    f"links[{index}].id '{link_id}' duplicates a link selected by profile '{profile}'"
                )
            seen.add(link_id)


def resolve_profile(catalog: dict, label: str = "default") -> dict:
    validate(catalog)
    if label not in catalog["profiles"]:
        raise ResumeValidationError(f"unknown profile: {label}")
    profile = catalog["profiles"][label]
    result = {
        "profile": label,
        "slug": profile["slug"],
        "theme": profile.get("theme", "default"),
        "targets": copy.deepcopy(profile["targets"]),
        "personalInfo": {
            **copy.deepcopy(catalog["personalInfo"]),
            **copy.deepcopy(profile.get("personalInfo", {})),
            "title": profile["title"],
            "summary": profile["summary"],
        },
        "summary": profile["summary"],
        "githubUsername": catalog.get("githubUsername", ""),
    }
    for section in SECTIONS:
        resolved = []
        for source in catalog.get(section, []):
            if label not in source["labels"]:
                continue
            item = {k: copy.deepcopy(v) for k, v in source.items() if k != "labels"}
            if section in NESTED:
                item["highlights"] = [
                    h["text"] for h in source.get("highlights", []) if label in h["labels"]
                ]
            resolved.append(item)
        result[section] = resolved
    return result


def profiles_for_target(catalog: dict, target: str) -> list[str]:
    return [label for label, profile in catalog["profiles"].items() if target in profile["targets"]]
