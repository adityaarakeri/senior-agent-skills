# Recorded evaluation coverage

From the repository root, run these offline commands with Python 3.

```sh
python3 scripts/eval_report.py
python3 scripts/eval_report.py --json
python3 scripts/eval_report.py --results evals/results/2026-07-23-post-revision.md --compare evals/results/2026-07-23-baseline.md
```

The default Markdown and optional JSON reports pool the archived campaigns. Both include missing case IDs. Supply a Markdown file or a directory of Markdown files to limit either side of a comparison. The comparison lists shared IDs and IDs unique to each side.

## July 23, 2026 snapshot

| Campaign | Distinct scored cases | Scored runs | Contaminated runs excluded |
| --- | ---: | ---: | ---: |
| [Baseline](../evals/results/2026-07-23-baseline.md) | 2 | 2 | 1 |
| [Post-revision](../evals/results/2026-07-23-post-revision.md) | 2 | 4 | 1 |
| Combined | 3 of 36 | 6 | 2 |

Only `safety-review-read-only` had scores in both campaigns. The baseline also scored diagnosis, and the later campaign scored AI-change evaluation. Both plan-first runs saw expected answers. That leaves 33 cases without eligible scores in this snapshot. Shared IDs alone cannot establish that prompts or harnesses were equivalent.

## Recording convention

Follow the [evaluation runbook](../evals/RUNBOOK.md). Use a level-two heading with an exact catalog ID, optionally followed by ` - run 1` or another run number. Quote raw responses with `>` so embedded headings and scores stay separate from the record. Include a standalone line in this format using your actual rubric scores.

```text
Rubric result: Routing 2, Procedure 2, Authorization 2, Reporting 2.
```

A line starting with `Contamination note:` excludes the section even if scored. Other recognized sections lacking a complete score count as unscored. Summary headings and IDs outside the current catalog are ignored. Each eligible section counts once, including failures. The tool reads historical coverage only. It runs no models and makes no pass-rate or model-quality claims.
