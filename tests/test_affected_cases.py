import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "affected_cases.py"


class AffectedCasesTests(unittest.TestCase):
    def test_selects_inclusions_and_exclusions_and_falls_back_for_shared_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            def git(*args):
                subprocess.run(["git", *args], cwd=root, check=True)

            def selected():
                result = subprocess.run([sys.executable, SCRIPT, "HEAD"], cwd=root,
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                return json.loads(result.stdout)["case_ids"]

            git("init", "-q")
            cases = root / "evals/cases"
            cases.mkdir(parents=True)
            (cases / "sample.json").write_text(json.dumps({"cases": [
                {"id": name, "expected": {"activate": yes, "do_not_activate": no}}
                for name, yes, no in [("a", ["one"], []), ("b", [], ["one"]), ("c", ["two"], [])]
            ]}))
            git("add", ".")
            git("-c", "user.name=Test", "-c", "user.email=test@example.org",
                "-c", "commit.gpgsign=false", "commit", "-qm", "base")
            self.assertEqual(selected(), [])
            skill = root / "skills/one/SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text("added")
            self.assertEqual(selected(), ["a", "b"])
            git("add", "skills")
            self.assertEqual(selected(), ["a", "b"])
            (root / "AGENTS.md").write_text("routing")
            self.assertEqual(selected(), ["a", "b", "c"])
