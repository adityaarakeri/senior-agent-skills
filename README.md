<div align="center">
<pre>
▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
██░▄▄▄░█░▄▄█░▄▄▀██▄██▀▄▄▀█░▄▄▀███░▄▄▀█░▄▄▄█░▄▄█░▄▄▀█▄░▄████░▄▄▄░█░█▀██▄██░██░██░▄▄
██▄▄▄▀▀█░▄▄█░██░██░▄█░██░█░▀▀▄███░▀▀░█░█▄▀█░▄▄█░██░██░█████▄▄▄▀▀█░▄▀██░▄█░██░██▄▄▀
██░▀▀▀░█▄▄▄█▄██▄█▄▄▄██▄▄██▄█▄▄███░██░█▄▄▄▄█▄▄▄█▄██▄██▄█████░▀▀▀░█▄█▄█▄▄▄█▄▄█▄▄█▄▄▄
</pre>

![Ten playbooks](https://img.shields.io/badge/PLAYBOOKS-10-1f6feb?style=for-the-badge)
![Agent Skills](https://img.shields.io/badge/FORMAT-SKILL.md-238636?style=for-the-badge)
![No dependencies](https://img.shields.io/badge/DEPENDENCIES-NONE-d29922?style=for-the-badge)

[Quick start](#quick-start) | [The ten skills](#the-ten-skills) | [Repo layout](#repo-layout) | [Tuning](#tuning-for-your-team) | [Contributing](#contributing) | [Limitations](#honest-limitations)

</div>

Ten portable playbooks that make a coding agent behave like a careful senior engineer instead of an enthusiastic intern. They cover the whole loop: understand the repo, plan risky work, build test-first, debug scientifically, refactor safely, audit for dead code, review the diff, prove completion, and keep git history clean.

Each one is a plain `SKILL.md` file following the Agent Skills open standard, so the same folder works in Claude Code, Codex CLI, Google Antigravity, OpenCode, GitHub Copilot, Cursor, and anything else that reads the format. Tools reading the `~/.agents/skills/` interop path (Amp, Cline, and a growing list) are covered automatically. For the rare harness that only reads `AGENTS.md`, there's a drop-in index that gets you the same behavior manually.

---

## Quick start

Clone or download the repository, then use the installer for your platform.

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

Both installers target `~/.claude/skills/`, `~/.codex/skills/`, Antigravity's global path `~/.gemini/config/skills/`, the legacy `~/.gemini/skills/` (enterprise Gemini CLI only, since Google retired the consumer tiers on June 18, 2026), and the interop path `~/.agents/skills/`. They also install user-level Copilot and Cursor skills. OpenCode needs no directory of its own because it natively scans both `.claude/skills` and `.agents/skills`.

Project installs target `.claude/skills/`, `.codex/skills/`, `.agents/skills/`, and `.github/skills/`. Links keep every harness connected to this canonical copy; copy mode creates independent files instead.

> [!IMPORTANT]
> Then start a fresh agent session so it rescans its skills. That's it.

> [!NOTE]
> **For AGENTS.md-only harnesses:** vendor the `skills/` folder into your repo and paste the table from this repo's `AGENTS.md` into your project's `AGENTS.md`. The agent reads the index, sees a task match, and opens the playbook itself.

> [!NOTE]
> **For GitHub Copilot:** Copilot is repo-scoped, so run `./install.sh --project` from inside your repo. That writes `.github/skills/` (Copilot's native path), which you then commit so the whole team gets the skills on clone. Copilot also auto-reads a repo's `.claude/skills/`, so a project install covers it twice.

---

## Why skills and not one giant AGENTS.md

Think of a restaurant. The menu is short: dish names and one-line descriptions. The recipe book in the kitchen is enormous, but the cook only opens the page for the dish that actually got ordered.

Skills work the same way. The agent always carries the menu (each skill's name and description, roughly a hundred tokens apiece). Only when a task matches does it load the full playbook into context. Stuff all ten playbooks into AGENTS.md instead and you pay for every word on every single prompt, and past a certain wall-of-text size the agent starts skimming anyway. The loading trick has a name, progressive disclosure, and it's the main reason the format scales past three or four skills.

---

## The ten skills

| Skill | Fires when | The rule it enforces |
|:---|:---|:---|
| [`repo-recon`](skills/repo-recon/SKILL.md) | you land in unfamiliar code | map before you touch |
| [`plan-first`](skills/plan-first/SKILL.md) | the change is wide, deep, or irreversible | plans are cheaper than rework |
| [`tdd-loop`](skills/tdd-loop/SKILL.md) | building features or fixing bugs | red, then green, never fake the green |
| [`debug-protocol`](skills/debug-protocol/SKILL.md) | something's broken, cause unknown | reproduce first, one hypothesis at a time |
| [`evaluate-ai-changes`](skills/evaluate-ai-changes/SKILL.md) | prompts, models, RAG, tools, or agent behavior change | evaluate quality, safety, latency, and cost |
| [`safe-refactor`](skills/safe-refactor/SKILL.md) | restructuring without behavior change | small steps, tests between each |
| [`dead-code-audit`](skills/dead-code-audit/SKILL.md) | hunting unused code before a cleanup | confidence-ranked findings, never silent deletion |
| [`self-review`](skills/self-review/SKILL.md) | the diff is finished | read it like a hostile reviewer |
| [`verify-done`](skills/verify-done/SKILL.md) | you're about to say "done" | evidence or it didn't happen |
| [`git-hygiene`](skills/git-hygiene/SKILL.md) | anything touches version control | atomic commits, no destructive surprises |

They map to phases of one loop. A typical feature may move through recon, TDD, self-review, and verification. A production bug moves from diagnosis to a TDD regression fix and verification. An AI-system change combines `evaluate-ai-changes` for probabilistic quality with `tdd-loop` for deterministic adapters. A cleanup pass runs `dead-code-audit` for the report, then `self-review` and `verify-done` once deletions are confirmed and applied. Load only one or two skills per phase, then hand off as the task changes.

Why ten and not twenty? Triggering degrades as the catalog grows. Every description competes for attention, so this pack keeps phase boundaries explicit and adds behavioral routing cases for every skill. Each entry earns its place by covering a phase nothing else in the pack duplicates.

---

## Repo layout

```text
senior-agent-skills/
|-- README.md                  you are here
|-- RUNBOOK.md                 install, trigger, and debug guide
|-- BLOG.md                    the ideas behind the pack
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

Repository validation checks names, allowed frontmatter, links, evaluation schema, known skill references, and positive/negative case coverage:

```bash
python -m unittest discover -s tests -v
python scripts/validate_repo.py
```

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