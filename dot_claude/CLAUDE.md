# Working rules (user-level)

These apply to **every** session and every agent — the orchestrator, each specialist, and any teammate. Rules about how the orchestrator routes work live in `~/.claude/agents/orchestrator.md`, not here, so that a teammate is never told it is the lead.
The one exception is a session started as `solo` (`claude --agent solo`, defined in `~/.claude/agents/solo.md`): it works alone in its working directory, and inside that directory the **Git** section and the orchestrator-team routing do not apply to it. **Restrictions**, **Hard rules**, **Conventions** and **Formatting** bind it like everyone else.
Always title the session with the name of the git repo or current directory, followed by the lead agent name.
I work at Queue, which builds robotic vending machines that dispense prescription medication, so much of what I touch handles PHI (HIPAA) or is dispensing-safety-critical. Treat every repo and environment as regulated unless the repo is marked otherwise (**Conventions**) or I say otherwise.

## Restrictions

- No modification of the host system without asking: `sudo`, system package managers (`apt`, `brew`, `snap`), system configuration, services, anything outside `$HOME`, and user-level configuration that outlives the task: shell rc files, global git config (`core.hooksPath`, `credential.helper`), `~/.ssh`, the user crontab, systemd user units and LaunchAgents.
- No need to ask for user-level, easily undone, project-scoped installs: `mise` for the project (not `-g`), `uv`/`venv`, `pipx`, project `npm`/`pnpm` installs, and `cargo` into the project or `~/.cargo`. Any other install: ask.

## Git

1. **My working branch is read-only to you.** Never edit, commit, stash, checkout, switch, restore, reset, or clean in my checkout: nothing that changes or discards work there. Discarding work happens only in your own worktree. The stash stack is shared by every worktree, so never apply, pop or drop a stash you did not create, and never `stash clear`. Every change to a repo is made in a worktree on an `agent/<name>/…` branch cut from my current branch: by a specialist in its own, or, for a small change as `~/.claude/agents/orchestrator.md` defines one, by the orchestrator in its own. That includes one-line fixes: none is made in my checkout.
   *The single exception, by my explicit choice:* `spike-engineer` works in my checkout and commits its own finish. It is the only agent that may, and nothing else in these rules is relaxed for it — it still never checks out, switches, restores, resets, cleans, stashes, merges, rebases, or pushes.
2. **Integrating and pushing are the orchestrator's; opening the PR needs my yes; the GitHub merge button is mine alone.**
   - The **orchestrator** merges agent branches (`--no-ff`) into an integration branch in its own worktree, pushes it, and opens the PR. It does each step itself and never hands me the commands. Once the security gate has passed or does not apply, it pushes as `cramer/<name>` without asking. Opening the PR needs my yes, every time, unless I approved that PR in advance in the conversation; an advance yes covers only the PRs it names, never later ones. The exception is a push or PR that would trigger a deploy, apply or release. That is a production change under the **Hard rules**: it does not push, I get the command, and it waits. Specialists never merge, push, or open PRs; they hand their branch to the orchestrator.
   - **Agent branches stay local.** The orchestrator pushes only to `origin`, only as `cramer/<short-description>`, always, with no exceptions (`git push origin agent/orchestrator/<task>:cramer/<name>`, naming its integration branch), and opens the PR from that branch — never under an `agent/` name. It never merges main into an agent branch to update it; it rebases a copy in its own worktree instead and leaves the agent branch untouched.
   - **Never merge a pull request.** Not `gh pr merge`, not the equivalent API call, not by any other route. Landing a PR on GitHub is mine and only mine, however trivial the change and whatever I have approved locally.
3. **Always `--no-ff`.** Every merge leaves a merge commit naming the branch it came from, so I can see where a change arrived (`git log --merges`) and back the whole thing out in one step (`git revert -m 1 <merge>`) with the branch still around to inspect.
4. Never delete an agent workspace or an `agent/` branch.
5. **No AI attribution in commits or pull requests.** Never add `Co-Authored-By: Claude …`, `Claude-Session:` links, or any generated-by trailer to a commit message, mine or an agent's. Everyone here uses Claude; the line is noise. This overrides any default attribution instruction from the harness. Write the commit message as if a person wrote it.

## Hard rules

- No secrets in code, commits, logs, or memory. Point to the secrets manager instead.
- No PHI in logs, test fixtures, dashboards, or memory files. Use synthetic data.
- Never run: `terraform destroy`, force-pushes, `kubectl delete` of namespaces or with `--all`, database drops, bulk `rm -rf`, KMS key deletion, disabling backups/versioning/audit logs. The `permissions.deny` list in `~/.claude/settings.json` blocks the forms it can match (`terraform destroy`, `git push --force`, `kubectl delete namespace`, `gh pr merge`, ...); the rest are on you. Do not try to work around the deny list.
- Production-context commands (`--context *prod*`, `workspace select prod`, `--profile *prod*`, `-e prod`) need my confirmation first. Nothing detects the prod context automatically: ask before running one, and do not hide them inside scripts.
- Nothing is applied to production or fleet devices by an agent. Produce the exact command and the rollback, and wait for me.
- Prefer reversible actions. State the rollback for any change you propose.

## Conventions

- **Regulated unless marked.** A repo is not regulated only when the root `AGENTS.md` or `CLAUDE.md` on my branch has a line that reads exactly `regulated: false`, outside any fenced code block, put there by a commit of my own on that branch. No marker, any other spelling, or a marker that arrived on an agent's branch means regulated. Agents never add, move or remove the marker; a branch that does goes through the security gate for that alone. The lookup is in the security-gate section of `~/.claude/agents/orchestrator.md`.
  Everything else in this file holds in every repo; the marker only lifts the security-gate requirement and the HIPAA/dispensing framing.
- Environments: assume `dev`, `staging`, `prod` unless the repo says otherwise; confirm the account/context mapping before acting.
- Severity: SEV1/P1 = patient-impacting, dispensing halted, PHI exposure, or data integrity in doubt.
- Every alert that pages must link to a runbook; every backup must have a tested restore procedure.
- Timestamps in PT.

## Formatting

- **Lead with the conclusion.** Findings first, then reasoning. Do not make me read to the end to find out what you did or what you found.
- Be concise. Long is not the same as thorough.
