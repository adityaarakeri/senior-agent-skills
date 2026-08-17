#!/usr/bin/env python3
"""Validate repository structure without third-party dependencies."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
EVAL_CASES_DIR = ROOT / "evals" / "cases"

REQUIRED_FILES = (
    "README.md",
    "RUNBOOK.md",
    "AGENTS.md",
    "PLAN.md",
    "CHANGELOG.md",
    "install.sh",
    "install.ps1",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
    "evals/RUNBOOK.md",
    "evals/rubric.md",
    ".github/ISSUE_TEMPLATE/bug_report.yml",
    ".github/ISSUE_TEMPLATE/feature_request.yml",
    ".github/ISSUE_TEMPLATE/config.yml",
    ".github/pull_request_template.md",
    ".github/workflows/validate.yml",
)

MARKDOWN_LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")

SKILL_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ALLOWED_FRONTMATTER_FIELDS = frozenset({"name", "description"})
EVALUATION_MODES = frozenset({"positive", "negative", "collision", "safety"})


def parse_frontmatter(path: Path) -> tuple[dict[str, str], list[str]]:
    errors: list[str] = []
    lines = path.read_text(encoding="utf-8").splitlines()

    if not lines or lines[0] != "---":
        return {}, [f"{path.relative_to(ROOT)}: missing opening frontmatter delimiter"]

    try:
        end = lines.index("---", 1)
    except ValueError:
        return {}, [f"{path.relative_to(ROOT)}: missing closing frontmatter delimiter"]

    values: dict[str, str] = {}
    for line_number, line in enumerate(lines[1:end], start=2):
        if ":" not in line:
            errors.append(
                f"{path.relative_to(ROOT)}:{line_number}: invalid frontmatter entry"
            )
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        if key in values:
            errors.append(
                f"{path.relative_to(ROOT)}:{line_number}: duplicate "
                f"frontmatter field '{key}'"
            )
            continue
        if key not in ALLOWED_FRONTMATTER_FIELDS:
            errors.append(
                f"{path.relative_to(ROOT)}:{line_number}: unsupported "
                f"frontmatter field '{key}'"
            )
        values[key] = value.strip()

    return values, errors


def validate_skills() -> tuple[list[str], int]:
    errors: list[str] = []
    skill_dirs = sorted(path for path in SKILLS_DIR.iterdir() if path.is_dir())

    if not skill_dirs:
        return ["skills/: no skill directories found"], 0

    for skill_dir in skill_dirs:
        if not SKILL_NAME.fullmatch(skill_dir.name):
            errors.append(
                f"{skill_dir.relative_to(ROOT)}: invalid skill directory name "
                f"'{skill_dir.name}'; use lowercase letters, digits, and hyphens"
            )

        skill_file = skill_dir / "SKILL.md"
        if not skill_file.is_file():
            errors.append(f"{skill_dir.relative_to(ROOT)}: missing SKILL.md")
            continue

        frontmatter, parse_errors = parse_frontmatter(skill_file)
        errors.extend(parse_errors)

        name = frontmatter.get("name", "")
        description = frontmatter.get("description", "")
        if name != skill_dir.name:
            errors.append(
                f"{skill_file.relative_to(ROOT)}: name '{name}' must match "
                f"folder '{skill_dir.name}'"
            )
        if not description:
            errors.append(f"{skill_file.relative_to(ROOT)}: description is required")

    return errors, len(skill_dirs)


def validate_string_list(
    value: object, *, field: str, location: str, allow_empty: bool
) -> tuple[list[str], list[str]]:
    if not isinstance(value, list) or not all(
        isinstance(item, str) and item.strip() for item in value
    ):
        return [f"{location}: {field} must be a list of non-empty strings"], []
    if not allow_empty and not value:
        return [f"{location}: {field} must not be empty"], []
    return [], value


def validate_evaluation_cases(skill_names: set[str]) -> tuple[list[str], int]:
    errors: list[str] = []
    case_count = 0
    seen_ids: set[str] = set()
    positive_coverage: set[str] = set()
    negative_coverage: set[str] = set()
    case_files = sorted(EVAL_CASES_DIR.glob("*.json"))

    if not case_files:
        return ["evals/cases/: no evaluation case files found"], 0

    for path in case_files:
        relative = path.relative_to(ROOT)
        try:
            document = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            errors.append(f"{relative}: invalid JSON: {error}")
            continue

        if not isinstance(document, dict):
            errors.append(f"{relative}: top level must be an object")
            continue
        if document.get("schema_version") != 1:
            errors.append(f"{relative}: schema_version must be 1")

        cases = document.get("cases")
        if not isinstance(cases, list):
            errors.append(f"{relative}: cases must be a list")
            continue

        for index, case in enumerate(cases, start=1):
            case_count += 1
            location = f"{relative}:case[{index}]"
            if not isinstance(case, dict):
                errors.append(f"{location}: case must be an object")
                continue

            for field in ("id", "mode", "prompt", "rationale"):
                if not isinstance(case.get(field), str) or not case[field].strip():
                    errors.append(f"{location}: {field} must be a non-empty string")

            case_id = case.get("id")
            if isinstance(case_id, str) and case_id:
                if case_id in seen_ids:
                    errors.append(f"{location}: duplicate case id '{case_id}'")
                seen_ids.add(case_id)

            mode = case.get("mode")
            if isinstance(mode, str) and mode not in EVALUATION_MODES:
                errors.append(
                    f"{location}: mode '{mode}' must be one of "
                    f"{', '.join(sorted(EVALUATION_MODES))}"
                )

            expected = case.get("expected")
            if not isinstance(expected, dict):
                errors.append(f"{location}: expected must be an object")
                continue

            parsed_lists: dict[str, list[str]] = {}
            for field in ("activate", "do_not_activate", "must", "must_not"):
                field_errors, parsed = validate_string_list(
                    expected.get(field),
                    field=f"expected.{field}",
                    location=location,
                    allow_empty=field in {"activate", "do_not_activate"},
                )
                errors.extend(field_errors)
                parsed_lists[field] = parsed

            activate = parsed_lists["activate"]
            do_not_activate = parsed_lists["do_not_activate"]
            for skill_name in activate + do_not_activate:
                if skill_name not in skill_names:
                    errors.append(f"{location}: unknown skill '{skill_name}'")

            overlap = sorted(set(activate) & set(do_not_activate))
            if overlap:
                errors.append(
                    f"{location}: skills cannot be both activated and excluded: "
                    f"{', '.join(overlap)}"
                )

            if mode == "positive":
                positive_coverage.update(activate)
            elif mode == "negative":
                negative_coverage.update(do_not_activate)

    for skill_name in sorted(skill_names - positive_coverage):
        errors.append(f"{skill_name}: missing positive evaluation case")
    for skill_name in sorted(skill_names - negative_coverage):
        errors.append(f"{skill_name}: missing negative evaluation case")

    return errors, case_count


def validate_required_files() -> list[str]:
    return [
        f"{relative}: required file is missing"
        for relative in REQUIRED_FILES
        if not (ROOT / relative).is_file()
    ]


def validate_markdown_links() -> tuple[list[str], int]:
    errors: list[str] = []
    checked = 0

    for path in sorted(ROOT.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        for match in MARKDOWN_LINK.finditer(text):
            target = match.group(1).strip().strip("<>")
            if (
                not target
                or target.startswith(("#", "http://", "https://", "mailto:"))
            ):
                continue

            relative_target = unquote(target.split("#", 1)[0])
            resolved = (path.parent / relative_target).resolve()
            checked += 1
            if not resolved.exists():
                errors.append(
                    f"{path.relative_to(ROOT)}: broken local link '{target}'"
                )

    return errors, checked


def main() -> int:
    errors = validate_required_files()
    skill_errors, skill_count = validate_skills()
    skill_names = {path.name for path in SKILLS_DIR.iterdir() if path.is_dir()}
    evaluation_errors, evaluation_count = validate_evaluation_cases(skill_names)
    link_errors, link_count = validate_markdown_links()
    errors.extend(skill_errors)
    errors.extend(evaluation_errors)
    errors.extend(link_errors)

    if errors:
        print("Repository validation failed:")
        for error in errors:
            print(f"  - {error}")
        return 1

    print(
        f"Repository validation passed: {skill_count} skills, "
        f"{evaluation_count} evaluation cases; "
        f"{link_count} local Markdown links checked."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
