# Senior Agent Skills launch kit

## Repository profile

**About** — Ten Markdown skills for debugging, test-first development, code review and verification with coding agents.

**Topics** — `agent-skills`, `claude-code`, `codex`, `opencode`, `code-review`, `tdd`, `debugging`

## Community post

What did your coding agent actually test before it said “done”?

I put together [ten engineering playbooks](https://github.com/adityaarakeri/senior-agent-skills) for coding agents. Try the verification skill on a pending change.

```bash
npx skills add adityaarakeri/senior-agent-skills --skill verify-done
```

Open a new session and ask “Use verify-done to check this diff. Which commands passed, which failed, and what remains unverified? Leave the code unchanged.”

[Watch the demo](demo.mp4) or try the [evaluation cases](../evals/RUNBOOK.md). If a skill fired at the wrong time, I’d appreciate a minimal example with the agent name, prompt and expected behavior. Please remove private project details.

## Maintainer outreach

I’m testing how coding agents distinguish a request to diagnose a failure from permission to fix it. Would you be interested in comparing one public example across our workflows? I can share the [routing cases and scoring rubric](https://github.com/adityaarakeri/senior-agent-skills/tree/main/evals) and send back the results, including failures.

## First month

1. Verify the published install command in a clean project and record the initial skills.sh count.
2. Share the demo in a developer community that welcomes project posts. Replace relative links with public URLs before posting.
3. Turn reported misroutes into anonymized evaluation cases and rerun the same prompts.
4. Ask relevant maintainers about joint tests. Compare weekly install changes alongside feedback and unresolved regressions.
