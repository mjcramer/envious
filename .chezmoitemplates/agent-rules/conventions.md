- **Regulated unless marked.** A repo is not regulated only when the root `AGENTS.md` or `CLAUDE.md` on my branch has a line that reads exactly `regulated: false`, outside any fenced code block, put there by a commit of my own on that branch. No marker, any other spelling, or a marker that arrived on an agent's branch means regulated. Agents never add, move or remove the marker; a branch that does goes through the security gate for that alone. {{ if eq .harness "claude" }}The lookup is in the security-gate section of `~/.claude/agents/orchestrator.md`.{{ else }}{{ fail (printf "agent-rules/conventions.md has no wording for harness %q" .harness) }}{{ end }}
  Everything else in this file holds in every repo; the marker only lifts the security-gate requirement and the HIPAA/dispensing framing.
- Environments: assume `dev`, `staging`, `prod` unless the repo says otherwise; confirm the account/context mapping before acting.
- Severity: SEV1/P1 = patient-impacting, dispensing halted, PHI exposure, or data integrity in doubt.
- Every alert that pages must link to a runbook; every backup must have a tested restore procedure.
- Timestamps in PT.
