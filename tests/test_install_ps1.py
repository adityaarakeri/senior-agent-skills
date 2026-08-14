from __future__ import annotations

import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
INSTALLER = ROOT / "install.ps1"
POWERSHELL = shutil.which("pwsh") or shutil.which("powershell")
SKILL_NAMES = sorted(path.name for path in (ROOT / "skills").iterdir() if path.is_dir())
PROJECT_TARGETS = (
    Path(".claude/skills"),
    Path(".codex/skills"),
    Path(".agents/skills"),
    Path(".github/skills"),
)


@unittest.skipUnless(POWERSHELL, "PowerShell is required to exercise install.ps1")
class PowerShellInstallerTests(unittest.TestCase):
    def run_installer(
        self, workdir: Path, *arguments: str
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                POWERSHELL,
                "-NoLogo",
                "-NoProfile",
                "-NonInteractive",
                "-File",
                str(INSTALLER),
                *arguments,
            ],
            cwd=workdir,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_project_copy_installs_every_skill_and_skips_existing_copies(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            workdir = Path(temp_dir)

            first = self.run_installer(workdir, "--project", "--copy")

            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertIn(f"Installed {len(SKILL_NAMES) * len(PROJECT_TARGETS)}, skipped 0.", first.stdout)
            for target in PROJECT_TARGETS:
                for skill_name in SKILL_NAMES:
                    installed = workdir / target / skill_name / "SKILL.md"
                    self.assertTrue(installed.is_file(), installed)
                    self.assertFalse(installed.is_symlink(), installed)

            second = self.run_installer(workdir, "-Project", "-Copy")

            self.assertEqual(second.returncode, 0, second.stderr)
            self.assertIn(
                f"Installed 0, skipped {len(SKILL_NAMES) * len(PROJECT_TARGETS)}.",
                second.stdout,
            )

    def test_project_link_points_each_destination_at_the_canonical_skill(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            workdir = Path(temp_dir)

            result = self.run_installer(workdir, "--project")

            self.assertEqual(result.returncode, 0, result.stderr)
            for target in PROJECT_TARGETS:
                for skill_name in SKILL_NAMES:
                    source = ROOT / "skills" / skill_name
                    installed = workdir / target / skill_name
                    self.assertTrue(installed.exists(), installed)
                    self.assertTrue(installed.samefile(source), installed)

    def test_unknown_option_fails_without_creating_install_directories(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            workdir = Path(temp_dir)

            result = self.run_installer(workdir, "--unknown")

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Unknown option: --unknown (try --help)", result.stderr)
            for target in PROJECT_TARGETS:
                self.assertFalse((workdir / target).exists())

    def test_help_describes_modes_without_installing(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            workdir = Path(temp_dir)

            result = self.run_installer(workdir, "--help")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(".\\install.ps1 --copy", result.stdout)
            self.assertIn(".\\install.ps1 --project", result.stdout)
            for target in PROJECT_TARGETS:
                self.assertFalse((workdir / target).exists())


if __name__ == "__main__":
    unittest.main()
