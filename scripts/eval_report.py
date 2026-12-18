"""Summarize offline evaluation records."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

import validate_repo as repo

SCORE = re.compile(
    r"^Rubric result:\s+Routing [012],\s+Procedure [012],\s+Authorization [012],\s+Reporting [012]\b",
    re.MULTILINE,
)


def coverage(path, ids):
    files = sorted(path.rglob("*.md")) if path.is_dir() else [path]
    if not files:
        raise ValueError(f"No Markdown files in {path}")
    runs = Counter()
    contaminated = unscored = 0
    for file in files:
        sections = re.split(r"^## ", file.read_text(encoding="utf-8"), flags=re.MULTILINE)
        for section in sections[1:]:
            heading, _, body = section.partition("\n")
            case = re.sub(r" - run [0-9]+$", "", heading.strip())
            if case not in ids:
                continue
            if re.search(r"^Contamination note:", body, re.MULTILINE):
                contaminated += 1
            elif SCORE.search(body):
                runs[case] += 1
            else:
                unscored += 1
    return {"cases": len(ids), "runs": runs, "contaminated": contaminated,
            "unscored": unscored, "missing": sorted(ids - runs.keys())}


def markdown(data):
    print("# Recorded evaluation coverage\n")
    print("| Metric | Count |\n| --- | ---: |")
    print(f"| Cases with scores | {len(data['runs'])} / {data['cases']} |")
    print(f"| Scored runs | {sum(data['runs'].values())} |")
    print(f"| Contaminated sections excluded | {data['contaminated']} |")
    print(f"| Unscored sections | {data['unscored']} |")
    print("\n## Scored runs by case\n")
    for case, count in sorted(data["runs"].items()):
        print(f"- `{case}` × {count}")
    for key, cases in data.get("comparison", {}).items():
        print(f"\n## {key.replace('_', ' ').capitalize()}\n")
        print(", ".join(f"`{case}`" for case in cases) or "None")
    print("\n## Cases without scores\n")
    for case in data["missing"]:
        print(f"- `{case}`")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=repo.ROOT / "evals/results",
                        help="Markdown campaign file or directory (default all campaigns)")
    parser.add_argument("--compare", type=Path, help="Baseline file or directory")
    parser.add_argument("--json", action="store_true", help="Emit JSON instead of Markdown")
    args = parser.parse_args()
    try:
        errors, _ = repo.validate_evaluation_cases({p.parent.name for p in repo.SKILLS_DIR.glob("*/SKILL.md")})
        if errors:
            parser.error("\n".join(errors))
        ids = {case["id"] for file in repo.EVAL_CASES_DIR.glob("*.json")
               for case in json.loads(file.read_text(encoding="utf-8"))["cases"]}
        data = coverage(args.results, ids)
        if args.compare:
            baseline = coverage(args.compare, ids)["runs"].keys()
            current = data["runs"].keys()
            data["comparison"] = {"shared": sorted(current & baseline),
                                  "baseline_only": sorted(baseline - current),
                                  "current_only": sorted(current - baseline)}
    except (OSError, ValueError) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(data, indent=2, sort_keys=True))
    else:
        markdown(data)


if __name__ == "__main__":
    main()
