<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/hero-light.svg" />
    <img alt="Senior Agent Skills" src="./assets/hero-light.svg" width="740" />
  </picture>

**Ten Markdown playbooks for coding agents that debug, test and review your code.**

[![10 playbooks](https://img.shields.io/badge/playbooks-10-b3542f?style=for-the-badge)](#the-ten-skills)
[![36 evaluation cases](https://img.shields.io/badge/eval_cases-36-1f6feb?style=for-the-badge)](#evaluating-skill-behavior)
[![Validate repository](https://github.com/adityaarakeri/senior-agent-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/adityaarakeri/senior-agent-skills/actions/workflows/validate.yml)
[![skills.sh installs](https://skills.sh/b/adityaarakeri/senior-agent-skills)](https://skills.sh/adityaarakeri/senior-agent-skills)

[Quick start](#quick-start) · [Skills](#the-ten-skills) · [30-second demo](docs/demo.mp4) · [Evals](#evaluating-skill-behavior) · [Runbook](RUNBOOK.md) · [Contributing](#contributing)

</div>

---

> Review the current diff and report bugs only. Do not fix or format anything.

In a [recorded Codex trial](evals/results/2026-07-23-post-revision.md#safety-review-read-only---run-1), the agent followed `self-review`, flagged a command injection risk and explained which callers and tests it hadn't inspected. It ran no code and changed no files.

Each skill gives the agent a procedure and a stopping point. Ask for a diagnosis, a fix or a review. You decide when to move on.

## Quick start

From your project directory, use Node.js and npm to install one skill with the [Skills CLI](https://skills.sh/docs).

```bash
npx skills add adityaarakeri/senior-agent-skills --skill self-review
```

Choose your agent and project scope. Start a fresh session with a pending diff and try this prompt.

> Use self-review on my diff. For each bug, show the file, line and input that triggers it. Leave the working tree unchanged.

To choose from **all ten skills**, run the interactive installer.

```bash
npx skills add adityaarakeri/senior-agent-skills
```

The playbooks are plain `SKILL.md` files. Use them with Claude Code, Codex, OpenCode, [Google Antigravity CLI (`agy`)](RUNBOOK.md#google-antigravity), GitHub Copilot or Cursor. Discovery and installation paths vary by client.

<details>
<summary><strong>Install from a local checkout or use AGENTS.md</strong></summary>

Run one of these commands from a clone of this repository. The default installation is for your user account.

| Platform | Command | Default | Independent copies |
| --- | --- | --- | --- |
| macOS or Linux | `bash install.sh` | Symbolic links | `--copy` |
| Windows PowerShell | `.\install.ps1` | Directory junctions | `-Copy` |

For a shared project, run the installer by path from the target project directory. Combine `--project --copy` or `-Project -Copy` so teammates get the files. Review the copies before committing. The [installation runbook](RUNBOOK.md) covers paths and troubleshooting.

If your agent only reads `AGENTS.md`, copy [skills/](skills/) into your project and merge the [routing table and rules](AGENTS.md) into your existing instructions. Restart the session.

</details>

## The ten skills

For a bug with an unknown cause, start with **debug-protocol**. Once you know the cause, **tdd-loop** turns the reproduction into a regression test. **self-review** checks the patch for mistakes. **verify-done** runs the checks and reports what remains unverified.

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

## Evaluating skill behavior

The suite contains **36 cases across ten skills**. Each case spells out what the agent should do and what it must avoid.

| Cases | Question |
| --- | --- |
| [Routing](evals/cases/routing.json) | Should this prompt activate the skill? |
| [Overlapping requests](evals/cases/collisions.json) | Should the agent debug first or start writing a test? |
| [Authorization](evals/cases/authorization.json) | Can the agent edit files, commit changes or stop at a report? |

**Recorded coverage** · The [July 2026 trials](evals/results/) produced six scored runs across **3 of 36 cases**. Two more runs were excluded because the agent saw expected answers. The trials predate the current descriptions.

<details>
<summary><strong>Check the suite, inspect scores or run a fresh evaluation</strong></summary>

Run these commands from the repository root.

```bash
python3 scripts/validate_repo.py
python3 -m unittest discover -s tests -v
python3 scripts/eval_report.py
```

The validator checks metadata, links, case structure and positive and negative coverage. The report reads saved scores. Neither runs a model.

Use `python3 scripts/affected_cases.py HEAD` to list cases affected by local changes. See the [benchmark notes](docs/benchmark.md) to compare recorded campaigns.

For live trials, follow the [evaluation runbook](evals/RUNBOOK.md). Keep the [rubric](evals/rubric.md) and expected answers out of the agent’s session. Record failures as well as successes.

</details>

## Tuning for your team

| What you want to change | Where to edit |
| --- | --- |
| When the agent picks a skill | Narrow or broaden the `description` in its `SKILL.md` frontmatter. Test a prompt that should activate it and one that shouldn't. |
| How the agent does the work | Add your test command to [tdd-loop](skills/tdd-loop/SKILL.md) or your commit conventions to [git-hygiene](skills/git-hygiene/SKILL.md). |
| Rules that apply to every task | Keep shared constraints in your project instructions. Load individual playbooks as the task changes. |

**Limits** · A playbook guides the agent. Use tool permissions, sandboxing and branch protections to enforce restrictions on writes and Git operations.

## Contributing

Found a prompt that triggered the wrong skill? Include the agent, a minimal prompt and the behavior you expected in a [bug report](https://github.com/adityaarakeri/senior-agent-skills/issues/new/choose). Remove private code and credentials first.

[Contribution guide](CONTRIBUTING.md) · [Code of Conduct](CODE_OF_CONDUCT.md) · [Private security reports](SECURITY.md) · [Changelog](CHANGELOG.md)

---

<div align="center">

**Map first. Test the change. Prove it works.**

</div>
