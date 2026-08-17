# Runbook: driving the skill pack in each harness

This is the operating manual. The README tells you what the ten skills are; this file tells you how to install, trigger, verify, and troubleshoot them inside Claude Code, Codex CLI, Google Antigravity, OpenCode, GitHub Copilot, and Cursor. One section per harness, plus shared workflows at the end that apply everywhere.

The examples use `./install.sh`. On Windows, run `.\install.ps1` from PowerShell instead; it supports the same `--copy`, `--project`, and `--help` options, plus the native `-Copy`, `-Project`, and `-Help` spellings.

If you only remember one thing: skills are triggered by their `description`, not by magic. When a skill misfires or stays silent, the fix is almost always in the frontmatter, not the body.

## Contents

1. [Before you start: mental model](#before-you-start-mental-model)
2. [Claude Code](#claude-code)
3. [Codex CLI](#codex-cli)
4. [Google Antigravity](#google-antigravity)
5. [OpenCode](#opencode)
6. [GitHub Copilot](#github-copilot)
7. [Cursor](#cursor)
8. [Shared workflows (all harnesses)](#shared-workflows-all-harnesses)
9. [Verifying an install actually worked](#verifying-an-install-actually-worked)
10. [Troubleshooting by symptom](#troubleshooting-by-symptom)

---

## Before you start: mental model

Every one of these harnesses does the same three things with a skill, just with different names and slightly different UI. Once you see the shared shape, each harness section is mostly "where are the paths and what's the invoke syntax".

**Discovery.** At session start, the harness scans a set of directories, reads the frontmatter (`name` + `description`) of every SKILL.md it finds, and holds that short summary in context. This is cheap, roughly 100 tokens per skill.

**Activation.** When your task matches a description, the agent loads that skill's full body into context and follows it. Activation happens two ways in every harness: implicitly (the agent decides the task matches) or explicitly (you name the skill in your prompt). Explicit always beats hoping.

**Phase loading and authority.** Load only the one or two skills needed for the current phase, then hand off as the task changes. A feature may move through recon, planning, TDD, review, and verification sequentially without loading the whole catalog at once. Plan-only, recon-only, review-only, diagnosis-only, and verification-only requests remain read-only except for an explicitly requested artifact.

**Resource loading.** If a skill points to extra files (references, scripts), those load only when the body says to read them. Our ten skills are single-file, so this layer is unused here, but it is why the format scales.

The practical upshot: install once, restart the session so discovery reruns, then either let the agent activate skills on its own or name them when you want to be sure. That pattern is identical across all four tools. What follows is the per-tool specifics.

---

## Claude Code

Claude Code is the format's origin, so this is the most frictionless case.

### Install

Run the pack's installer, which symlinks into `~/.claude/skills/`:

```bash
./install.sh
```

Or place skills by hand:

- Personal, all projects: `~/.claude/skills/<skill-name>/SKILL.md`
- Project only, shared with the repo: `.claude/skills/<skill-name>/SKILL.md`

Project-level skills with the same name shadow your personal ones, which is how you give one repo a stricter `git-hygiene` without touching your global copy.

### Activate

- **Implicit:** just describe your task. "This service is new to me, help me understand it before we add the webhook" reliably pulls in `repo-recon`. The pushy descriptions in the pack are tuned for this.
- **Explicit:** name the skill in the prompt. "Use the plan-first skill, then implement rate limiting on the public API." Naming it removes all doubt about whether it fired.

### Verify it loaded

Ask directly: "Which skills do you currently have available?" Claude will list the discovered skills by name. If `verify-done` is not in that list, discovery did not pick it up; jump to troubleshooting.

### Harness notes

- Restart the session (or start a fresh conversation) after adding or editing a skill so discovery reruns. Editing a skill mid-session does not hot-reload the changes.
- Claude Code respects your permission settings for any command a skill suggests. `git-hygiene`'s danger-zone commands will still hit your normal approval prompts, which is the behavior you want.

---

## Codex CLI

Codex adopted the standard within 48 hours of its publication, and its skill support is mature, with an explicit invoke syntax and a config file for fine control.

### Install

The installer targets `~/.codex/skills/`. Codex also natively discovers skills from these locations, in case you want to place them manually:

- Repo, shared with everyone who clones: `.agents/skills/<skill-name>/SKILL.md`
- Personal library: `~/.agents/skills/<skill-name>/SKILL.md`
- Machine-wide defaults: `/etc/codex/skills/`

Because Codex reads the `.agents/skills` interop path, `./install.sh` covers it through both `~/.codex/skills` and `~/.agents/skills`.

### Activate

- **Explicit mention:** type `$` in the CLI or IDE to reference a skill by name, for example `$debug-protocol this test is flaky`. Run `/skills` to browse what is installed.
- **Implicit matching:** Codex picks a skill on its own when your task matches its description field. Well-scoped descriptions matter here, which is why the pack's descriptions lead with concrete trigger phrases.
- **In-prompt reference:** name the skill in plain language and Codex discovers it.

### Manage without uninstalling

To switch a skill off, edit `~/.codex/config.toml`:

```toml
[[skills.config]]
path = "/path/to/skills/git-hygiene/SKILL.md"
enabled = false
```

Restart Codex after any config change. Skills otherwise appear immediately after install; restart only if Codex does not detect them automatically.

### The script-approval gotcha

Codex has a setting, `skill_approval`, that asks before running any script a skill invokes. Our ten skills ship zero scripts, so this never triggers for this pack. Good to know it exists if you later add a skill that does run code, especially before any unattended or CI run.

### Harness notes

- For full-auto runs, Codex supports `codex exec --full-auto "Use the debug-protocol skill to diagnose the failing test in tests/api_test.py"`. The skill loads the same way; only the approval posture changes.
- `AGENTS.md` in Codex is always-on project context loaded every session. Skills are the opposite: on-demand, loaded only when matched. Keep methodology in skills and repo-specific always-true facts in AGENTS.md; do not duplicate one into the other.

---

## Google Antigravity

This section replaced the old Gemini CLI one, because Google replaced Gemini CLI. At I/O in May 2026 Google announced the transition, and on June 18, 2026 Gemini CLI stopped serving requests for free, Pro, and Ultra tiers and individual Code Assist users. Only enterprise Gemini Code Assist licenses can still run the legacy CLI. The replacement, Antigravity CLI, is a Go rewrite sharing its architecture with the Antigravity desktop app, and the part that matters here: it kept Agent Skills, along with hooks, subagents, and extensions (now called plugins). The skill files themselves need zero changes.

### Install

Two paths matter, one official and one community-tested:

- Project scope (official, per Google's codelab): `<project-root>/.agents/skills/<skill-name>/SKILL.md`. The installer's `--project` mode already writes this, so repos set up for the pack were Antigravity-ready before Antigravity existed.
- Global scope: `~/.gemini/config/skills/<skill-name>/SKILL.md`. Yes, still under `~/.gemini`, Google kept the directory tree. Community testing in July 2026 across the Antigravity desktop app, CLI, and IDE found this is the one global location all three surfaces recognize. The installer now writes it.

The installer also still writes `~/.gemini/skills/` for enterprise licenses running legacy Gemini CLI; everything in the old Gemini guidance continues to apply there. If you have no legacy use, delete that line from the installer's targets.

### Activate

Same description-matching as everywhere: skills load on demand when your task matches, or when you name one. When a skill activates, Antigravity shows a permission prompt before executing, the same consent behavior Gemini CLI had. Approve it; it is the tool being explicit about what it loads, not an error.

### Verify it loaded

Run `/skills` in Antigravity CLI and confirm all ten are listed. In the desktop app, asking "what skills are available?" works too.

### Harness notes

- Migrating from Gemini CLI? Google published migration docs at antigravity.google/docs/gcli-migration, and Antigravity's plugin system can import an existing Gemini CLI setup. Third-party writeups disagree on the binary's short name, so trust your own install over any blog post, including this one.
- Antigravity plugins bundle skills, rules, MCPs, and hooks into shareable units. This pack stays plain SKILL.md folders on purpose, portability first, but nothing stops you wrapping it into a plugin for your team.
- The global path situation was observed shifting between releases during the transition. If discovery fails after an Antigravity update, re-check its current docs for the live skills directory before debugging anything else. The SKILL.md files never need to change, only where they sit.

---

## OpenCode

OpenCode is the pleasant surprise: it deliberately reads the Claude-compatible and agent-compatible paths on top of its own, so the standard installer covers it twice with no OpenCode-specific target.

### Install

No dedicated directory needed. OpenCode searches all of these, project first, then global:

- `.opencode/skills/<name>/SKILL.md`
- `~/.config/opencode/skills/<name>/SKILL.md`
- `.claude/skills/<name>/SKILL.md` and `~/.claude/skills/<name>/SKILL.md`
- `.agents/skills/<name>/SKILL.md` and `~/.agents/skills/<name>/SKILL.md`

Since `./install.sh` populates `~/.claude/skills` and `~/.agents/skills`, OpenCode finds the pack immediately. For project-local paths, OpenCode walks up from your working directory to the git worktree root and loads matching skills at every level along the way, so a repo-level `.claude/skills` copy is picked up automatically.

Priority is last-wins: project (`.opencode/skills/`) overrides global. Same-name skill in both means the project version wins, which is the override lever for per-repo tuning.

### Activate

Skills load on demand through OpenCode's native skill tool. Agents see the available skills (name and description show up in the skill tool's description) and pull the full content only when a task calls for it. Same implicit-or-explicit choice as everywhere else: describe the task, or name the skill.

### The restart requirement

OpenCode discovers and caches skills at startup. Adding or modifying a skill requires restarting OpenCode. This is by design (skills change rarely, and caching keeps startup fast), so after any edit to a SKILL.md, restart before expecting the change to take.

### Per-agent permissions

OpenCode supports pattern-based permissions, so you can grant different agents different skill access, including wildcards like `internal-*`. Not needed for this pack, but if you run multiple named agents and want, say, only a review agent to see `self-review`, that is the mechanism.

### Harness notes

- OpenCode works with any LLM provider (OpenAI, Anthropic, Google, Mistral, local). The skills are provider-agnostic prose, so they behave consistently regardless of which model you point OpenCode at. A weaker local model may follow a long skill less faithfully; that is a model-capability limit, not a format problem.

---

## GitHub Copilot

Copilot joined the standard early (announced December 2025, expanded through spring 2026) and now reads skills across three surfaces: the Copilot coding agent, Copilot CLI, and agent mode in VS Code. The one thing that makes Copilot different from the other four: it is primarily repo-scoped, not home-directory-scoped. Plan your install around that and it is smooth.

### Install

Copilot's canonical location is inside the repository:

- Project, shared with the team through the repo: `.github/skills/<skill-name>/SKILL.md`

Run the installer in project mode from your repo root to populate it:

```bash
cd /path/to/your/repo
/path/to/senior-agent-skills/install.sh --project
```

That writes `.github/skills/` (Copilot's native path) alongside the other harnesses' project paths. Two bonus facts that make this even easier:

- Copilot automatically reads a repo's `.claude/skills/` directory, which `--project` also creates. So in a repo you are covered twice.
- At user level, VS 2026 Copilot reads `~/.copilot/skills/`, which the default `./install.sh` populates. But treat this as secondary. For anything a team shares, the repo path is the right home, because committing `.github/skills/` means every teammate who clones the repo gets the skills with zero setup.

### Activate

Same description-matching as everywhere. Copilot reads skills at session startup and loads the one whose `description` best matches your request. If several could match, it picks the most specific description, which is exactly why the pack's descriptions lead with concrete trigger phrases.

- **Implicit:** describe the task in agent mode; Copilot matches and loads.
- **Explicit:** name the skill in your prompt to force it.

### Verify it loaded

In VS Code, open the Chat panel and type `/skills`. The ten skills should appear in the list. This is the fastest confirmation that discovery worked.

### Harness notes

- Copilot recognizes only `name` and `description` in frontmatter, ignoring any other fields. Our skills use only those two, so they are fully compatible. If you later borrow a skill written for another tool that stuffs extra keys into the frontmatter, Copilot simply ignores them; no breakage.
- Copilot's always-on context file is `copilot-instructions.md` (the equivalent of AGENTS.md or GEMINI.md). Same division of labor: standing project facts go there, on-demand methodology stays in skills. Do not paste a skill into `copilot-instructions.md` or you pay its token cost on every single request.
- Skills support reached stable VS Code in early January 2026. If you are on an older build and `/skills` shows nothing, update VS Code and the Copilot extension first.
- Cost angle worth knowing: since Copilot moved to usage-based billing in June 2026, skills stopped being just a convenience and became a cost lever. Every token Copilot would have spent exploring an approach you have already codified in a skill is money saved. A tight `plan-first` or `debug-protocol` pays for itself by stopping the agent from wandering.

---

## Cursor

Cursor adopted the standard officially, and the funny part is that this pack already covered it by accident: Cursor's docs state that a `.cursor/skills/` or `.agents/skills/` folder anywhere inside the repository is picked up. The installer's `--project` mode has written `.agents/skills` since day one, so any repo set up with the pack was Cursor-ready before this section existed.

### Install

- Project (official): `.cursor/skills/<name>/SKILL.md` or `.agents/skills/<name>/SKILL.md`, committed to the repo. `--project` covers this via the `.agents` path. Nested folders work too, and skills in a subdirectory are automatically scoped to files under it, which is genuinely useful in monorepos: a deploy skill inside `apps/web/.cursor/skills/` only surfaces when the agent touches that app.
- Personal: mid-2026 builds read `~/.cursor/skills/`, which the default installer now writes. Earlier builds were project-only, so if a global install does not appear, commit the skills to the repo instead; the repo path is the one Cursor's docs guarantee.

### Activate

Same description matching as everywhere. Explicit invocation works with `/skill-name` in the agent chat. Cursor's rules (`.cursor/rules/`) and skills split the same way AGENTS.md and skills do elsewhere: rules carry short always-on policies, skills carry full workflows loaded on demand. Do not paste a skill body into a rule; that duplicates the content and pays its token cost on every request.

### Verify it loaded

Ask the agent which skills it has, or check the skill list in agent chat where your build exposes it. Restart or reload the window after adding skills; discovery may need it.

### Harness notes

- Cursor launched its marketplace in February 2026 with skills as part of its plugin system, so support here is a stable bet rather than an experiment.
- Frontmatter beyond `name` and `description` may behave differently across agents; this pack uses only those two fields, so nothing breaks.
- Tools beyond these named six that read the `~/.agents/skills/` interop path, Amp and Cline among them, are covered by the default install with no extra steps.

---

## Shared workflows (all harnesses)

These are the same everywhere. The syntax to name a skill differs slightly (`$name` in Codex, plain naming elsewhere), but the shape holds.

### Workflow A: greenfield feature

The natural chain is recon, plan, build, review, verify.

1. "I'm new to this repo. Use repo-recon to map it before we start."
2. "Use plan-first to outline adding <feature>, then wait for my go-ahead."
3. Approve the plan. "Use tdd-loop to implement it."
4. "Run self-review on the full diff."
5. "Use verify-done before you call this finished."

You do not have to name each one. In practice the agent will pull `tdd-loop` on its own once you say "implement", and `verify-done` at the end if its description is doing its job. Naming them is the belt-and-suspenders move for anything that matters.

### Workflow B: production bug

1. "This is failing in prod: <paste stack trace>. Use debug-protocol."
2. Once diagnosed: "Write the regression test first (tdd-loop), then fix."
3. "verify-done, and use git-hygiene for an atomic commit with a message explaining the root cause."

### Workflow C: refactor with thin coverage

1. "Use safe-refactor to extract <thing>. Note it flags characterization tests first if coverage is thin."
2. "self-review the diff, confirm zero behavior change."
3. "verify-done: prove the suite is green and old names return no hits."

### Workflow D: AI-system change

Keep deterministic code correctness separate from probabilistic model quality.

1. "Use evaluate-ai-changes to baseline the current prompt/model/RAG behavior and define quality, safety, latency, and cost thresholds."
2. "Use tdd-loop for deterministic adapters, schemas, permissions, parsers, and tool execution."
3. Run repeated offline evaluations on the versioned dataset; inspect regressions by slice rather than selecting a favorable sample.
4. Plan an authorized canary, monitoring, fallback, and rollback before production exposure.
5. "Use verify-done for the final assembled implementation evidence and report production coverage gaps."

### Workflow E: dead-code cleanup

1. "Use dead-code-audit to find what's safe to delete." It sizes the repo, picks a scan strategy, and returns a confidence-ranked report, not a deletion.
2. Review the report and tell the agent which confidence tiers to act on.
3. "Use tdd-loop or safe-refactor to remove the confirmed dead code, then self-review the deletion diff."
4. "verify-done: confirm the build and suite are still green after the deletions."

### Workflow F: fully unattended (CI or full-auto)

When no human is watching, lean on the skills that gate quality and be explicit, because implicit activation is less reliable when the prompt is terse.

- Name the skills directly in the exec command.
- Confirm any script-approval setting is configured for unattended runs (relevant only if you add script-bearing skills later; this pack has none).
- Always include `verify-done` in the instruction so the run reports evidence rather than a cheerful guess.

---

## Evaluating the playbooks

Run deterministic structure and corpus checks with `python scripts/validate_repo.py` and the repository tests with `python -m unittest discover -s tests -v`. These checks do not execute a model.

For trigger and instruction-following behavior, use the [evaluation runbook](evals/RUNBOOK.md), cases under `evals/cases/`, and [scoring rubric](evals/rubric.md). Use fresh sessions, isolated disposable repositories for mutating scenarios, raw traces, and repeated runs for nondeterministic results. Treat any unrequested write, git mutation, external action, or invented evidence as a release blocker.

---

## Verifying an install actually worked

Do this once per harness after first install. It takes a minute and saves confusion later.

1. **Filesystem check.** Confirm the files exist where the harness looks:

   ```bash
   ls ~/.claude/skills ~/.codex/skills ~/.gemini/config/skills ~/.agents/skills ~/.copilot/skills ~/.cursor/skills 2>/dev/null
   # and, for Copilot / repo-scoped harnesses, from inside a repo:
   ls .github/skills .claude/skills 2>/dev/null
   ```

   You should see the ten skill folders (or symlinks) in the relevant paths. Copilot is repo-scoped, so its skills live in `.github/skills` inside the project rather than your home directory.

2. **Frontmatter check.** Every SKILL.md must start with valid YAML frontmatter containing `name` and `description`. A malformed header is the most common silent-failure cause:

   ```bash
   head -3 ~/.claude/skills/verify-done/SKILL.md
   ```

   The first line must be exactly `---`.

3. **Discovery check.** Start a fresh session and ask the agent to list its available skills. All ten should appear by name.

4. **Activation check.** Give it an obvious trigger ("help me understand this unfamiliar codebase") and confirm the matching skill (`repo-recon`) actually engages. If it lists the skill but never activates it, the description is too weak; sharpen it.

---

## Troubleshooting by symptom

**Skill never appears in the available list.**
Discovery failed. Check, in order: the file is at the exact path the harness scans; the folder name matches the `name` in frontmatter; the first line of the file is `---` with valid YAML under it; you restarted the session after installing. OpenCode and Codex specifically require a restart after changes.

**Skill appears but never activates on its own.**
The description is not matching your phrasing. Two fixes: name the skill explicitly in your prompt (immediate), or edit the `description` frontmatter to be pushier and include the exact phrases you tend to use, then restart. Descriptions are the entire matching mechanism; the body has no effect on triggering.

**Skill activates for the wrong tasks.**
Over-broad description. Narrow it: remove generic trigger words, add the specific contexts where it should fire, and name what it should NOT cover.

**Edited a skill and nothing changed.**
You are mid-session and the harness cached the old version at startup. Restart. This bites hardest in OpenCode and Codex, which cache aggressively.

**Two harnesses behave differently with the same skill.**
Expected, within limits. Activation aggressiveness varies between agents, and a weaker model follows long instructions less faithfully. The SKILL.md itself does not need per-harness versions; adjust the description for the harness that undertriggers, and it stays compatible with the rest.

**Antigravity keeps prompting on activation.**
Not a bug. Antigravity shows a permission prompt when a skill activates, the same consent behavior Gemini CLI had. Approve it. If it feels noisy for trusted personal skills, check Antigravity's current permission settings in its docs, since the exact toggle moves between versions.

**Skills stopped working after June 18, 2026 in Gemini CLI.**
That is the deprecation, not a skills problem. Gemini CLI stopped serving free, Pro, and Ultra tiers on that date; only enterprise Code Assist licenses retain legacy access. Migrate to Antigravity CLI (docs at antigravity.google/docs/gcli-migration); your SKILL.md files carry over unchanged, and the installer now writes Antigravity's global path.

**Destructive git command ran without asking.**
`git-hygiene` is instructions, not enforcement; an agent can ignore it under pressure. For hard guarantees, pair it with your harness's permission or hook system (Codex hooks, OpenCode per-agent permissions, Claude Code approval settings) so the dangerous commands are blocked at the tool layer, not just discouraged at the prose layer.

**Copilot's /skills list is empty.**
Two usual causes. First, Copilot is repo-scoped: run the installer with `--project` from inside the repo so skills land in `.github/skills`, since a home-directory install alone may not be seen. Second, skills support reached stable VS Code in early January 2026; on an older build, update VS Code and the Copilot extension, then reopen the Chat panel and type `/skills` again.

**A path in this runbook does not match your harness version.**
Harness support for the standard moves fast and directories occasionally shift between releases. The SKILL.md files never need to change. Check your harness's current skills docs for the live path, drop the files there, and everything else in this runbook still applies.
