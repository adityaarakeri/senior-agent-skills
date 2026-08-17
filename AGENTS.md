# Engineering skills index

This project carries a set of engineering playbooks under `skills/`. In this harness they are not loaded automatically, so this table is the trigger list: when the current phase matches a row, open that file and follow it before doing the work.

| When the current phase involves... | Open this file |
|---|---|
| An unfamiliar repo or module, "help me understand this codebase" | `skills/repo-recon/SKILL.md` |
| A risky, ambiguous, irreversible, or explicitly plan-only request | `skills/plan-first/SKILL.md` |
| Implementing a known feature, behavior change, or diagnosed fix | `skills/tdd-loop/SKILL.md` |
| An error, regression, or failure whose cause is unknown | `skills/debug-protocol/SKILL.md` |
| A behavior-preserving rename, move, extraction, or cleanup | `skills/safe-refactor/SKILL.md` |
| A prompt, model, RAG, tool, routing, or agent-policy change | `skills/evaluate-ai-changes/SKILL.md` |
| Finding dead, unused, or unreachable code before a cleanup | `skills/dead-code-audit/SKILL.md` |
| A completed diff or a user-requested code review | `skills/self-review/SKILL.md` |
| Evidence before a completion claim or a verification-only request | `skills/verify-done/SKILL.md` |
| An explicitly requested commit, branch, merge, rebase, push, or destructive git action | `skills/git-hygiene/SKILL.md` |

Rules of use:

- Load only the one or two skills needed for the current phase. A multi-phase task may use several skills sequentially; do not load the whole catalog at once.
- Keep plan-only, recon-only, review-only, diagnosis-only, and verification-only requests read-only except for an explicitly requested artifact.
- Use `debug-protocol` before `tdd-loop` when the cause is unknown; hand a confirmed fix to `tdd-loop`.
- Use `self-review` before `verify-done` on completed implementation work.
- Apply `verify-done` before declaring any coding task complete.
- Consult `git-hygiene` before every destructive git action, and do not mutate git state unless the user requested that workflow.
