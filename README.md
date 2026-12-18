# Senior Agent Skills

**Give your coding agent a repeatable way to diagnose bugs, review changes and prove fixes.**

[![skills.sh installs](https://skills.sh/b/adityaarakeri/senior-agent-skills)](https://skills.sh/adityaarakeri/senior-agent-skills)
[![Validate repository](https://github.com/adityaarakeri/senior-agent-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/adityaarakeri/senior-agent-skills/actions/workflows/validate.yml)

[Quick start](#quick-start) · [Ten example prompts](#the-ten-skills) · [Watch the demo](docs/demo.mp4) · [Runbook](RUNBOOK.md) · [36 evaluation cases](#evaluating-skill-behavior) · [Limitations](#honest-limitations)

Ten plain Markdown playbooks work with agents that read `SKILL.md`, including Claude Code, Codex, OpenCode, Antigravity, GitHub Copilot and Cursor. Each skill covers one phase of work. Start with one or install the full set.

## Quick start

From your project directory, use Node.js and npm to install the verification skill through the [Skills CLI](https://skills.sh/docs).

```bash
npx skills add adityaarakeri/senior-agent-skills --skill verify-done
```

Check the agent and destination before confirming. Open a fresh session in a project with a pending change and try this prompt.

> Use verify-done to check my current diff. Run the smallest relevant tests and show the command, result and what remains unverified. Leave the code and Git state unchanged.

You should get evidence you can inspect. If a test can’t run, the agent should explain why and leave that claim open.

To choose from all ten skills, run the interactive installer and select the ones you want.

```bash
npx skills add adityaarakeri/senior-agent-skills
```

### Local installers

Prefer a local checkout? Clone or download this repository. The commands below install for your user account by default. For project scope, run the installer by path from the target project directory with `--project` or `-Project`.

### macOS and Linux

```bash
cd senior-agent-skills
bash install.sh
```

The Bash installer creates symbolic links by default. Use `bash install.sh --copy` for independent copies or `bash install.sh --project` to install into the current repository instead of your home directory.

### Windows

Open PowerShell and run:

```powershell
cd senior-agent-skills
.\install.ps1
```

The PowerShell installer creates directory junctions by default, so Windows does not require administrator privileges or Developer Mode. Use `.\install.ps1 -Copy` for independent copies or `.\install.ps1 -Project` to install into the current repository. If script execution is blocked by your local PowerShell policy, run:

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

For shared projects, use copy mode with project scope so teammates receive real files instead of links into your checkout. Review the generated files before committing. See the [installation runbook](RUNBOOK.md) for paths and troubleshooting.

For agents that only read `AGENTS.md`, copy the `skills/` folder into your repository and merge the routing table and rules from [AGENTS.md](AGENTS.md) into your project instructions. Start a fresh session after installation.

## Why skills and not one giant AGENTS.md

A client that supports progressive disclosure can use names and descriptions to select a playbook, then load its instructions when needed. For example, diagnosing a failing test needs the debugging steps. The Git workflow can wait until you ask for a commit.

## The ten skills

| Skill | Example prompt |
|---|---|
| [`repo-recon`](skills/repo-recon/SKILL.md) | Trace an incoming checkout request from its route to the database. Show me the tests and leave files alone. |
| [`plan-first`](skills/plan-first/SKILL.md) | Plan the account migration, including rollback and validation. Stop before implementation. |
| [`tdd-loop`](skills/tdd-loop/SKILL.md) | Reject empty coupon codes. Show me a failing regression test before changing the validator. |
| [`debug-protocol`](skills/debug-protocol/SKILL.md) | The export test fails only in CI. Reproduce the failure and isolate its cause before proposing a fix. |
| [`evaluate-ai-changes`](skills/evaluate-ai-changes/SKILL.md) | Compare these two routing prompts on the same cases. Report misroutes and variation across runs. |
| [`safe-refactor`](skills/safe-refactor/SKILL.md) | Extract the pricing calculation into a helper while preserving rounding and existing behavior. |
| [`dead-code-audit`](skills/dead-code-audit/SKILL.md) | List unused exports with evidence and any dynamic lookup risks. Leave deletion for later. |
| [`self-review`](skills/self-review/SKILL.md) | Review the current diff for regressions. Rank findings by impact and cite file locations. Keep the review read-only. |
| [`verify-done`](skills/verify-done/SKILL.md) | Verify the timezone fix against the original failure. Include test output and anything you could not check. |
| [`git-hygiene`](skills/git-hygiene/SKILL.md) | Commit only the parser fix and its regression test. Preserve unrelated staged changes. |

They map to phases of one loop. A typical feature may move through recon, TDD, self-review, and verification. A production bug moves from diagnosis to a TDD regression fix and verification. An AI-system change combines `evaluate-ai-changes` for probabilistic quality with `tdd-loop` for deterministic adapters. A cleanup pass runs `dead-code-audit` for the report, then `self-review` and `verify-done` once deletions are confirmed and applied. Load only one or two skills per phase, then hand off as the task changes.

---

## Repo layout

```text
senior-agent-skills/
|-- README.md                  you are here
|-- RUNBOOK.md                 install, trigger, and debug guide
|-- docs/                      demo and launch materials
|-- AGENTS.md                  fallback index for skills-aware agents
|-- CONTRIBUTING.md            contributor workflow
|-- CODE_OF_CONDUCT.md         community standards
|-- SECURITY.md                private reporting policy
|-- CHANGELOG.md               release notes
|-- install.sh                 symlink/copy installer
|-- install.ps1                PowerShell symlink/copy installer
|-- scripts/validate_repo.py   dependency-free repository checks
|-- evals/                     routing, safety, and forward-test corpus
|-- .github/
|   |-- ISSUE_TEMPLATE/        structured bug and feature reports
|   |-- pull_request_template.md
|   \-- workflows/validate.yml
\-- skills/
    |-- repo-recon/SKILL.md
    |-- plan-first/SKILL.md
    |-- tdd-loop/SKILL.md
    |-- debug-protocol/SKILL.md
    |-- evaluate-ai-changes/SKILL.md
    |-- safe-refactor/SKILL.md
    |-- dead-code-audit/SKILL.md
    |-- self-review/SKILL.md
    |-- verify-done/SKILL.md
    \-- git-hygiene/SKILL.md
```

Each skill is just a folder with a `SKILL.md`: YAML frontmatter (`name` + `description`) on top, markdown instructions below. The description is the trigger; the body is the playbook. No scripts, no dependencies, nothing to build.

---

## Tuning for your team

- **Triggering feels off?** Edit the `description` in the frontmatter, that's the entire matching mechanism. Make it pushier ("use this whenever...") if a skill undertriggers, narrower if it fires on everything.
- **House rules?** Add them to the relevant skill body. Your commit convention goes in `git-hygiene`, your test framework quirks in `tdd-loop`. Keep each file well under 500 lines; past that, agents skim.
- **Per-project overrides:** most harnesses let project-level skills shadow user-level ones with the same name. Vendor a modified copy into `.claude/skills/` (or the equivalent) of the repo that needs it.

---

## Evaluating skill behavior

The **36 evaluation cases** cover all ten skills. They test [when a skill should activate](evals/cases/routing.json), [which skill takes priority](evals/cases/collisions.json) and [when an agent must stop for authorization](evals/cases/authorization.json).

The [July 2026 results](evals/results/) include six scored runs across three distinct cases. Two additional runs were excluded because the agent saw expected answers. These historical scores predate the current skill descriptions. Run `python3 scripts/eval_report.py` to see which cases still lack scores.

Run these checks to validate skill metadata, links, case structure and positive and negative coverage for each skill.

```bash
python3 -m unittest discover -s tests -v
python3 scripts/validate_repo.py
```

For a focused list of evaluation cases covering changes since the last commit, run `python3 scripts/affected_cases.py HEAD`. See the [benchmark](docs/benchmark.md) for scope and interpretation.

Those deterministic checks do not execute a model. Use the [evaluation runbook](evals/RUNBOOK.md), cases under `evals/cases/`, and [rubric](evals/rubric.md) for fresh-session forward tests. Retain raw successes and failures, repeat stochastic cases, and treat unrequested mutations or invented evidence as release blockers.

---

## Honest limitations

- Harness support for the standard moves fast and paths occasionally shift. If a symlink target here doesn't match your harness version, check its docs for the current skills directory; the SKILL.md files themselves won't need changes.
- Skills are instructions, not enforcement. An agent can still ignore a playbook under pressure. For hard guarantees on the destructive-git side, pair `git-hygiene` with your harness's permission or hook system.
- These are deliberately tool-agnostic, which means no harness-specific tricks (subagents, hooks, MCP calls). That's the price of portability, and for methodology skills it's the right trade.

---

## Contributing

PRs welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request, use the structured issue forms for bugs and feature requests, and report vulnerabilities privately through [SECURITY.md](SECURITY.md).

Participation in this project is governed by the [Code of Conduct](CODE_OF_CONDUCT.md).

---

<div align="center">

**Map first. Test the change. Prove it works.**

</div>
