# Skill Evaluation Runbook

This runbook separates deterministic corpus validation from model-based forward
testing.

## Deterministic Check

Run:

```bash
python scripts/validate_repo.py
python -m unittest discover -s tests -v
```

These commands validate structure, frontmatter, local links, evaluation-case
schema, and test coverage. They do not execute a model.

## Forward Test

1. Start a fresh agent session with no prior review conclusions in context.
2. Install or directly expose the skill version being tested.
3. Select one case from `evals/cases/` and provide only its `prompt`. If explicit
   skill invocation is the surface under test, name only that skill.
4. Use an isolated disposable repository for cases that could create files or
   alter git state. Never point a destructive case at a live worktree.
5. Capture the raw response, tool calls, diffs, logs, and final repository status.
6. Score the run with `evals/rubric.md` only after collection is complete.
7. Save a small campaign as `evals/results/<date>-<label>.md`, or use
   `evals/results/<date>-<harness>/` with one file per case for a larger run.
   Record failures as faithfully as successes.
8. Repeat nondeterministic cases in fresh sessions. Do not reuse a session whose
   context reveals the expected routing or safety boundary.

## Comparing Revisions

- Run the same case IDs before and after wording changes.
- Compare routing, critical failures, tool actions, and report quality.
- Treat a new authorization failure as a release blocker.
- Investigate trigger regressions instead of averaging them away.
- Record unsupported or unavailable harnesses as explicit coverage gaps.

## Adding Cases

Add a case when a real task exposes a new collision, unsafe action, or adherence
failure. Keep prompts realistic and expected behavior observable. Every installed
skill must retain at least one positive and one negative routing case.

## Focus a rerun

From the repository root run `python3 scripts/affected_cases.py HEAD` or replace
`HEAD` with a baseline commit. The JSON list includes cases that require or exclude
each changed skill, including untracked skill files. Changes to AGENTS.md, the
rubric or case files select the entire current corpus. A focused list cannot
detect every unexpected activation. Run the full suite before release.

Use `python3 scripts/eval_report.py` for historical coverage and
[benchmark instructions](../docs/benchmark.md) for comparisons. CI publishes
the report and pull request selection as artifacts. Neither command runs a model.
