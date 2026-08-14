# Contributing

Thanks for helping improve senior-agent-skills. Contributions should make the playbooks clearer, safer, or more portable without tying them to one coding harness.

## Before opening an issue

- Search existing issues before creating a new one.
- Use the bug report form for incorrect or unsafe behavior.
- Use the feature request form for a new playbook, rule, or supported harness.
- Report security problems privately as described in [SECURITY.md](SECURITY.md).

## Local setup

There are no project dependencies to install. Clone your fork, then run:

```bash
cd senior-agent-skills
bash -n install.sh
python -m unittest discover -s tests -v
python scripts/validate_repo.py
```

You can test an isolated installation without changing your home directory:

```bash
repo_root="$PWD"
workdir="$(mktemp -d)"
cd "$workdir"
"$repo_root/install.sh" --project --copy
```

Or from PowerShell:

```powershell
$repoRoot = $PWD
$workdir = New-Item -ItemType Directory (Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid()))
Set-Location $workdir
& "$repoRoot\install.ps1" --project --copy
```

## Changing a skill

Each skill lives at `skills/<name>/SKILL.md` and contains YAML frontmatter followed by the playbook.

- Use lowercase letters, digits, and hyphens for the folder and `name`; keep them identical.
- Keep frontmatter to `name` and `description` only.
- Put positive triggers and the nearest important exclusion in `description`; keep phase boundaries distinct from neighboring skills.
- Keep instructions concise, imperative, tool-agnostic, and explicit about read-only versus mutation authority.
- Add or update positive, negative, collision, and authorization cases under `evals/cases/`.
- Forward-test substantial wording changes in fresh sessions using [the evaluation runbook](evals/RUNBOOK.md) and retain raw results.
- Update the skill indexes, runbook, contributor guidance, and release notes when behavior or catalog membership changes.

## Pull requests

Keep pull requests focused. Explain the problem, behavior change, evaluation impact, and verification evidence. Include examples when wording changes could affect triggering.

Before submitting:

- Run `bash -n install.sh`.
- Run `python -m unittest discover -s tests -v`.
- Run `python scripts/validate_repo.py`.
- Review the complete diff for unrelated edits.
- Confirm that new Markdown links resolve.
- Confirm that no machine-specific paths, credentials, private evaluation data, or accidental generated files were added.
- Record unavailable harnesses or forward-test surfaces as explicit coverage gaps.

By participating, you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).
