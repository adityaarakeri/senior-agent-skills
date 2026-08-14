# Changelog

## Unreleased

### Added

- Added `install.ps1`, a Windows PowerShell equivalent of the shell installer,
  with copy, project, help, and junction-based default modes.
- Added `evaluate-ai-changes` for prompt, model, RAG, tool, routing, safety, latency, cost, and rollout evaluation.
- Added 34 routing, collision, and authorization cases with a forward-test rubric and runbook.
- Added deterministic validation for skill names, allowed frontmatter, evaluation schema, unique case IDs, known skill references, and positive/negative coverage.
- Added repository tests for the expanded validator and full test discovery in CI.

### Changed

- Hardened every existing skill against unrequested file, git, remote, production, or external-system mutations.
- Separated plan-only, review-only, diagnosis-only, and verification-only modes from implementation authority.
- Clarified handoffs between diagnosis and TDD, author review and final verification, deterministic code tests and AI-system evaluations, and pure refactors versus migrations.
- Expanded recon, planning, testing, debugging, refactoring, review, verification, and git guidance around trust boundaries, generated output, partial failure, rollout, rollback, privacy, and evidence reporting.
