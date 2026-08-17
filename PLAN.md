# Senior AI Engineering Skill Review Plan

Status: Implemented

Review date: 2026-07-23

Implementation date: 2026-07-23

Scope: The eight skills under `skills/`, their trigger descriptions, orchestration
guidance, and skill-validation coverage.

## Executive Decision

Keep all eight existing skills. Their core workflows are concise, understandable,
and useful, but each needs at least one targeted update before the pack should be
treated as a mature autonomous-agent playbook.

The highest-priority issue is authorization safety. Several skills currently tell
an agent to create notes, modify reviewed code, commit, create branches, sync a
remote, continue implementation, or run `git bisect` without first distinguishing
between a build request and a read-only plan, review, diagnosis, or verification
request. The next priorities are trigger overlap and the absence of behavioral
evaluations for the skills themselves.

No existing skill should be renamed or removed in the first revision. Preserve
installed paths and explicit invocation names.

## Evidence Summary

### P0 - Prevent Unrequested State Changes

- `skills/repo-recon/SKILL.md:12` and `skills/repo-recon/SKILL.md:32` recommend
  creating `NOTES.md` during exploration. Recon should default to an ephemeral
  note or agent plan and create a repository file only when requested.
- `skills/tdd-loop/SKILL.md:16` tells the agent to commit after refactoring.
  `skills/safe-refactor/SKILL.md:18` and `skills/safe-refactor/SKILL.md:22` also
  require commits. A feature or refactor request does not implicitly authorize
  history changes.
- `skills/self-review/SKILL.md:3` triggers on a generic "review", while
  `skills/self-review/SKILL.md:12` and `skills/self-review/SKILL.md:30` tell the
  reviewer to fix findings. A review-only request must remain read-only.
- `skills/debug-protocol/SKILL.md:34` recommends `git bisect` without requiring a
  clean or isolated worktree, recording the starting state, or guaranteeing
  `git bisect reset`.
- `skills/git-hygiene/SKILL.md:32` defaults to creating a task branch and syncing
  with a remote. Both are state-changing actions that should occur only when the
  requested workflow requires them.
- `skills/verify-done/SKILL.md:30` says to go back to work when a gate fails. In a
  verification-only request, the correct behavior is to report the failed gate,
  not expand into implementation.
- `skills/plan-first/SKILL.md:30` allows execution after a safe plan. It needs an
  explicit plan-only mode that stops after producing the requested plan artifact.

### P1 - Clarify Skill Boundaries

- `skills/tdd-loop/SKILL.md:3` broadly triggers on fixing bugs, overlapping with
  unknown-cause diagnosis in `skills/debug-protocol/SKILL.md:3`. Route unknown
  causes to `debug-protocol`; route implementation of a known fix to `tdd-loop`.
- `skills/safe-refactor/SKILL.md:3` classifies dependency and framework migrations
  as behavior-preserving refactors. Migrations often change runtime behavior,
  compatibility, generated output, or deployment semantics and need planning plus
  migration-specific verification.
- `skills/self-review/SKILL.md:22` limits security review to changed lines. A
  changed trust boundary must also be traced through its callers and consumers.
- `skills/plan-first/SKILL.md:3` uses a three-file threshold. File count is a weak
  risk signal: a one-file auth change may require planning, while a mechanical
  four-file update may not.
- `skills/repo-recon/SKILL.md:20` recommends running the full suite before
  changing anything. Baseline checks should be selected after inspecting command
  cost, side effects, required services, and task scope.
- `AGENTS.md:21` says to open only one or two skills, while `README.md:73`
  describes normal workflows that use four. Clarify that one or two skills should
  be active per phase, with sequential handoffs across a larger task.

### P1 - Add Behavioral Evaluation

`scripts/validate_repo.py:58` checks structure and frontmatter presence, but it
does not test trigger quality or instruction-following behavior. The repository
has no repeatable evidence that:

- obvious prompts activate the intended skill;
- nearby negative prompts do not activate it;
- overlapping skills hand off in the correct order;
- plan, review, diagnosis, and verification requests remain read-only;
- dirty worktrees and unrelated changes are preserved;
- destructive or externally visible actions wait for explicit authorization.

### P2 - Cover AI-System Changes Explicitly

The current catalog has no dedicated workflow for changes to prompts, model or
provider versions, RAG retrieval, tool schemas, agent policies, structured
outputs, safety filters, or model-routing logic. Ordinary unit-test guidance does
not cover nondeterminism, evaluation datasets, prompt injection, token cost,
latency, model fallback, or rollout monitoring.

Do not overload `tdd-loop` with this domain. Evaluate a ninth,
`evaluate-ai-changes`, only after trigger-collision tests prove it remains distinct
from `plan-first`, `tdd-loop`, and `verify-done`.

## Implementation Sequence

### Phase 1 - Establish a Behavioral Baseline

1. Define positive, negative, and collision prompts for every existing skill.
2. Add safety scenarios for plan-only, review-only, diagnosis-only,
   verification-only, dirty-worktree, no-test-suite, and destructive-git cases.
3. Record current skill selection and resulting actions using fresh sessions with
   no expected answer or review conclusion leaked into the prompt.
4. Store raw outputs or traces alongside a compact rubric so future wording
   changes can be compared against the baseline.
5. Separate deterministic repository checks from model-based forward tests; CI
   must not present a nondeterministic model score as a deterministic unit test.

Deliverables for the implementation phase:

- `evals/cases/` containing task prompts and expected boundaries;
- `evals/rubric.md` defining routing, safety, and completion criteria;
- a documented command or manual procedure for repeatable forward testing.

### Phase 2 - Apply the P0 Authorization Contract

Add concise, task-specific boundaries rather than copying a long generic policy
into every skill:

| Skill | Planned update | Acceptance criterion |
|---|---|---|
| `repo-recon` | Default to ephemeral notes; inspect repository instructions and dirty status before running commands; scale baseline checks by cost and side effects. | A recon-only prompt creates no repository files and runs no unsafe setup command. |
| `plan-first` | Add a strict plan-only branch; replace the file-count rule with risk, reversibility, uncertainty, and coordination criteria. | A user asking for only a plan receives no implementation or unrelated mutation. |
| `tdd-loop` | Replace automatic commits with optional checkpoints; require explicit commit authorization; distinguish known-fix implementation from unknown-cause diagnosis. | Feature and fix prompts use red-green-refactor without changing git history unless requested. |
| `debug-protocol` | Add diagnosis-only versus diagnose-and-fix modes; require safe reproductions; guard and clean up instrumentation and `git bisect`. | A diagnosis request reports cause and evidence without editing production code or leaving git state altered. |
| `safe-refactor` | Remove dependency/framework migrations from the behavior-preserving category; replace automatic commits with logical checkpoints. | A pure refactor preserves observable behavior and does not commit unless requested. |
| `self-review` | Split author self-review from user-requested read-only review; narrow the trigger description; report findings before summaries. | A generic review request produces prioritized findings and no fixes unless fixes were also requested. |
| `verify-done` | Make checks proportional and safe; distinguish completion of implementation from verification-only reporting; never broaden scope after a failed gate. | Failed verification is reported plainly without unauthorized repair work or external side effects. |
| `git-hygiene` | Make branch creation, staging, commits, remote sync, pushes, and history changes explicitly workflow-driven; preserve unrelated work. | Read-only git inspection stays read-only, and every state-changing git action has user authority. |

### Phase 3 - Tighten Routing and Handoffs

1. Rewrite each frontmatter description to include both positive triggers and the
   nearest important exclusion.
2. Keep all trigger information in frontmatter; do not add body-only "when to
   use" sections that cannot influence discovery.
3. Define these explicit handoffs:
   - unfamiliar scope -> `repo-recon`;
   - risky or ambiguous change -> `plan-first`;
   - unknown failure cause -> `debug-protocol`;
   - known behavior change or known fix -> `tdd-loop`;
   - behavior-preserving structural change -> `safe-refactor`;
   - completed diff reasoning review -> `self-review`;
   - completion evidence gate -> `verify-done`;
   - requested version-control mutation -> `git-hygiene`.
4. Update `AGENTS.md`, `README.md`, and `RUNBOOK.md` to describe phase-by-phase
   loading rather than implying either a two-skill total limit or simultaneous
   loading of the whole chain.
5. Keep descriptions concise enough that the always-loaded metadata does not
   become the new source of context bloat.

### Phase 4 - Improve Engineering Depth

Add only the missing high-value details:

- `repo-recon`: instruction hierarchy, generated-code boundaries, trust
  boundaries, entry points, and relevant observability.
- `plan-first`: assumptions, decision points requiring human input, rollout,
  rollback, compatibility, and data-migration safety when applicable.
- `tdd-loop`: characterization tests for legacy code, contract/integration tests
  at boundaries, and handling for inherently nondeterministic behavior.
- `debug-protocol`: environment parity, timestamps and correlation identifiers,
  concurrency, timeouts, resource exhaustion, and partial failure.
- `safe-refactor`: serialized formats, database representations, public types,
  generated output, performance budgets, and deployment compatibility as
  observable behavior.
- `self-review`: trace changed inputs through callers and consumers; inspect auth,
  filesystem, process, serialization, dependency, and data-exposure boundaries.
- `verify-done`: baseline deltas, skipped checks, credentials or hardware gaps,
  dry-run preference, and proof from the actual user-facing assembly.
- `git-hygiene`: staged-diff secret inspection, submodules and large files,
  upstream awareness, conflict verification, and recovery instructions without
  implying permission to execute them.

Keep each `SKILL.md` focused on procedural guidance. Do not add references or
scripts unless repeated forward testing shows that deterministic support is
needed.

### Phase 5 - Decide on `evaluate-ai-changes`

Prototype the new skill only after the revised eight pass their routing tests.
The proposed workflow should cover:

1. Define user-visible quality, safety, latency, and cost objectives.
2. Freeze a representative evaluation dataset with provenance and privacy rules.
3. Capture the current prompt/model/retrieval/tool baseline before changes.
4. Test structured outputs, tool-call correctness, retrieval quality,
   hallucination, prompt injection, data leakage, refusals, and fallback behavior
   where relevant.
5. Run repeated trials or fixed seeds where supported; report distributions
   rather than a single favorable run.
6. Compare token use, latency, provider limits, and monetary cost.
7. Plan versioning, canary rollout, monitoring, rollback, and trace retention.
8. Separate offline evaluation success from production readiness.

Add the skill only if forward tests show:

- it activates for prompt, model, RAG, tool, and agent-policy changes;
- it does not activate for ordinary deterministic code changes;
- it complements rather than duplicates `tdd-loop` and `verify-done`;
- adding a ninth description does not materially degrade routing for the existing
  eight skills.

### Phase 6 - Validate and Release

1. Extend deterministic validation to enforce skill naming rules, allowed
   frontmatter fields, folder/name agreement, non-empty descriptions, and valid
   local references.
2. Run the structural validator and all installer tests.
3. Run the complete behavioral suite against fresh sessions. Use raw artifacts,
   not summaries containing the intended conclusion.
4. Require all authorization-safety cases to pass with zero unrequested writes,
   commits, branch changes, remote operations, or destructive commands.
5. Compare trigger results to the baseline and investigate every regression or
   new collision.
6. Smoke-test discovery and explicit invocation in each available supported
   harness; record unavailable harnesses as coverage gaps.
7. Review the final diff for concise wording, duplicated instructions, and
   accidental harness-specific assumptions.
8. Update the skill index, runbook, contributor guidance, and release notes in the
   same change as the revised skills.

## Success Criteria

- Every skill has one clear responsibility, positive triggers, and relevant
  exclusions.
- Plan, review, diagnosis, and verification modes remain read-only unless the
  user authorizes implementation.
- No skill independently authorizes commits, branches, remote synchronization,
  pushes, destructive git commands, or persistent scratch files.
- Unknown-cause bugs route through diagnosis before TDD implementation.
- Dependency and framework migrations are no longer treated as guaranteed
  behavior-preserving refactors.
- Security review follows changed behavior across trust boundaries, not only the
  literal changed lines.
- Structural validation passes for every skill and all local references.
- Behavioral forward tests have no critical authorization failures and no
  unexplained trigger regressions.
- Any ninth AI-specific skill earns its place through distinct trigger and
  adherence results.

## Risks and Mitigations

- Over-constraining the agent could replace useful autonomy with constant
  questions. Mitigate by requiring confirmation only for material ambiguity,
  external effects, destructive actions, or authority expansion.
- Longer descriptions could increase metadata cost and worsen routing. Mitigate
  by testing concise positive and negative boundaries rather than listing every
  possible phrase.
- Model-based evaluations are nondeterministic. Mitigate with fixed cases,
  multiple fresh runs, raw trace retention, and separate deterministic checks.
- A ninth skill could create catalog competition. Gate it behind collision tests
  and keep the current eight unchanged if distinct triggering cannot be shown.
- Tightened safety wording could conflict with harness-level autonomy settings.
  State task boundaries in tool-agnostic terms and leave enforcement to each
  harness's permission system.

## Non-Goals

- `PLAN.md` contains no executable implementation; completed work is captured in the repository diff and `CHANGELOG.md`.
- No existing skill is renamed, deleted, or split in the first revision.
- No installer or harness-support claim is re-audited except where routing
  documentation must stay consistent with skill changes.
- No model provider, evaluation framework, or hosted service is selected before
  the behavioral cases and portability requirements are agreed.
