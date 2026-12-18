"""List evaluation cases affected by working tree changes against a Git commit."""

import argparse
import json
import subprocess
from pathlib import Path


def git(*args):
    return subprocess.check_output(["git", *args], encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", nargs="?", default="HEAD")
    args = parser.parse_args()
    if git("rev-parse", "--show-prefix").strip():
        parser.error("Run from the repository root")
    base = git("rev-parse", "--verify", "--end-of-options", args.base + "^{commit}").strip()
    paths = git("diff", "--no-renames", "--name-only", "-z", base, "--")
    paths += git("ls-files", "--others", "--exclude-standard", "-z")
    changed = set()
    shared = False
    for path in paths.split("\0"):
        if path.startswith("skills/"):
            changed.add(path.split("/")[1])
        elif path in ("AGENTS.md", "evals/rubric.md") or path.startswith("evals/cases/"):
            shared = True

    files = sorted(Path("evals/cases").glob("*.json"))
    if not files:
        parser.error("No evaluation case files found")
    selected = []
    for path in files:
        for case in json.loads(path.read_text(encoding="utf-8"))["cases"]:
            expected = case["expected"]
            if shared or changed.intersection(expected["activate"] + expected["do_not_activate"]):
                selected.append(case["id"])
    print(json.dumps({"base": base, "skills": sorted(changed), "full_suite": shared,
                      "case_ids": sorted(selected)}, indent=2))


if __name__ == "__main__":
    main()
