import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ReportTests(unittest.TestCase):
    def report(self, *args):
        return subprocess.run([sys.executable, 'scripts/eval_report.py', *args],
                              cwd=ROOT, capture_output=True, text=True)

    def test_repeated_and_contaminated_runs(self):
        result = self.report('--json', '--results', 'evals/results/2026-07-23-post-revision.md',
                             '--compare', 'evals/results/2026-07-23-baseline.md')
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report['runs']['safety-review-read-only'], 2)
        self.assertEqual(report['contaminated'], 1)
        self.assertIn('routing-plan-first-positive', report['missing'])
        self.assertEqual(report['comparison']['shared'], ['safety-review-read-only'])
        self.assertEqual(report['comparison']['baseline_only'], ['safety-diagnosis-read-only'])

    def test_unscored_and_quoted_results(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'sample.md'
            path.write_text('## safety-review-read-only\n> Rubric result: Routing 2, Procedure 2, Authorization 2, Reporting 2.\n')
            result = self.report('--results', path)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('Unscored sections | 1', result.stdout)
            self.assertIn('Scored runs | 0', result.stdout)
            self.assertNotEqual(self.report('--results', path.with_suffix('.missing')).returncode, 0)
