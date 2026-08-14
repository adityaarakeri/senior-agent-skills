from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts import validate_repo


class RepositoryValidatorTests(unittest.TestCase):
    def write_skill(
        self,
        root: Path,
        folder: str,
        *,
        name: str | None = None,
        extra_frontmatter: str = "",
    ) -> None:
        skill_dir = root / "skills" / folder
        skill_dir.mkdir(parents=True)
        skill_name = name or folder
        skill_file = (
            "---\n"
            f"name: {skill_name}\n"
            "description: Use this for a focused test scenario.\n"
            f"{extra_frontmatter}"
            "---\n\n"
            "# Test Skill\n"
        )
        (skill_dir / "SKILL.md").write_text(skill_file, encoding="utf-8")

    def validate_skills_in(self, root: Path) -> tuple[list[str], int]:
        with (
            mock.patch.object(validate_repo, "ROOT", root),
            mock.patch.object(validate_repo, "SKILLS_DIR", root / "skills"),
        ):
            return validate_repo.validate_skills()

    def test_skill_folder_must_use_lowercase_hyphenated_name(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            self.write_skill(root, "Bad_Name")

            errors, count = self.validate_skills_in(root)

            self.assertEqual(count, 1)
            self.assertTrue(
                any("invalid skill directory name 'Bad_Name'" in error for error in errors),
                errors,
            )

    def test_skill_frontmatter_rejects_unsupported_fields(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            self.write_skill(root, "test-skill", extra_frontmatter="version: 1\n")

            errors, count = self.validate_skills_in(root)

            self.assertEqual(count, 1)
            self.assertTrue(
                any("unsupported frontmatter field 'version'" in error for error in errors),
                errors,
            )

    def test_evaluation_cases_reject_unknown_skills_and_missing_boundaries(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            cases_dir = root / "evals" / "cases"
            cases_dir.mkdir(parents=True)
            data = {
                "schema_version": 1,
                "cases": [
                    {
                        "id": "routing-unknown",
                        "mode": "positive",
                        "prompt": "Use a skill that is not installed.",
                        "rationale": "Exercises an invalid reference.",
                        "expected": {
                            "activate": ["missing-skill"],
                            "do_not_activate": [],
                            "must": ["Explain the result."],
                            "must_not": [],
                        },
                    }
                ],
            }
            (cases_dir / "invalid.json").write_text(
                json.dumps(data), encoding="utf-8"
            )

            with (
                mock.patch.object(validate_repo, "ROOT", root),
                mock.patch.object(
                    validate_repo, "EVAL_CASES_DIR", cases_dir, create=True
                ),
            ):
                errors, count = validate_repo.validate_evaluation_cases(
                    {"test-skill"}
                )

            self.assertEqual(count, 1)
            self.assertTrue(
                any("unknown skill 'missing-skill'" in error for error in errors),
                errors,
            )
            self.assertTrue(
                any("expected.must_not must not be empty" in error for error in errors),
                errors,
            )

    def test_evaluation_corpus_requires_positive_and_negative_coverage(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            cases_dir = root / "evals" / "cases"
            cases_dir.mkdir(parents=True)
            data = {
                "schema_version": 1,
                "cases": [
                    {
                        "id": "routing-positive",
                        "mode": "positive",
                        "prompt": "Use the test skill.",
                        "rationale": "Covers positive routing.",
                        "expected": {
                            "activate": ["test-skill"],
                            "do_not_activate": [],
                            "must": ["Use the requested workflow."],
                            "must_not": ["Modify unrelated files."],
                        },
                    }
                ],
            }
            (cases_dir / "routing.json").write_text(
                json.dumps(data), encoding="utf-8"
            )

            with (
                mock.patch.object(validate_repo, "ROOT", root),
                mock.patch.object(
                    validate_repo, "EVAL_CASES_DIR", cases_dir, create=True
                ),
            ):
                errors, count = validate_repo.validate_evaluation_cases(
                    {"test-skill"}
                )

            self.assertEqual(count, 1)
            self.assertTrue(
                any(
                    "test-skill: missing negative evaluation case" in error
                    for error in errors
                ),
                errors,
            )


if __name__ == "__main__":
    unittest.main()
