# Codex CLI configuration: design

Date: 2026-12-05 (PT). Status: **design, revision 2, nothing implemented**.
Author: system-designer. Scope: a Codex CLI setup managed by this repo that is
"similar" to `dot_claude/`, including the orchestrator-led team.
Researched against Codex CLI **0.174.0** (released 2026-12-04) and OpenAI's docs as
fetched on 2026-12-05; sources are `[S1]`..`[S27]` in section 11. Compared with
`main` at f9e2852.
This repo carries no `regulated: false` marker, so it is treated as regulated:
`security-reviewer` reviews this design before anything is built (section 7).

## What changed in revision 2

Cramer answered the open decisions. The effect on the design:

| Decision | Answer | What changed |
|---|---|---|
| D0 cleared for regulated repos | **Yes.** Sign-in not stated | No longer a blocker; one open line in section 8 |
| D1 shape | **"I want the agent team."** | Revision 1 recommended role sessions and no team. Replaced by section 5: a Codex orchestrator that launches each specialist as its own headless Codex process in its own crew workspace, reviews through a read-only reviewer process, and integrates and pushes through `crew` |
| D2 pushing | **Codex may push; PRs need his yes.** Same rules as the Claude orchestrator | Revision 1 forbade pushing. Section 3.3 is new: still no profile with network access; `crew push` is the one allowed push path and builds the refspec itself |
| D3 approvals | **Him** (`user`) | As recommended |
| D4 plain `codex` in his checkout | **Undecided** | Designed for read-only; section 5.7 says what changes otherwise |
| D5 templates | **Yes**, with byte-identity tests | Section 4 is now a decision; the orchestrator text is split into shared and per-tool parts |
| D6 models | **OK**: model unset, effort only | As recommended |
| D7 Linux install | **"Latest release."** | Revision 1 pinned a version. Section 6.2 is new: newest release, SHA-256 checked, signature checked where possible, adopted only if the offline safety probes pass |
| D8 `/etc/codex` floor | **OK**: deferred | As recommended |

Also updated for `main` (f9e2852): the `agent-row` mod replaced
`subagentStatusLine`, and `Edit(~/.claude/mods/**)` joined the deny list
(section 2). New decisions this revision raises are N1-N6 in section 8.

## Conclusions

1. **The team is built from processes, not from Codex subagents.** Native
   subagents inherit the parent's directory, sandbox and approvals [S12], so they
   cannot be a specialist in its own workspace or a read-only reviewer. Instead
   the lead runs `crew codex start <role> <task>`: `crew` makes the usual
   `<repo>.<role>.<task>` workspace on `agent/<role>/<task>` and starts a headless
   `codex exec` there under that role's profile and sandbox. Native subagents are
   kept only for read-only exploration inside the lead.
2. **No Codex profile gets network access or a writable `.git`, the lead
   included.** Everything that changes git state or leaves the machine goes
   through one of six `crew` verbs that a rule lets out of the sandbox (two of
   them only after Cramer's prompt), and each verb validates its own arguments. That is how pushing works
   without reopening the deny-list problem: `crew push <name>` takes a name, not a
   refspec, and can only produce
   `git push origin agent/orchestrator/<task>:refs/heads/cramer/<name>`.
3. **Boundary, gate, speed bump.** The OS sandbox is the boundary. `crew`'s
   checks are a gate we own and test. Codex's command rules are a speed bump that
   routes commands; when a rule fails to match, the command lands back in the
   sandbox and, if it needs the network, in front of Cramer. Section 3.3 lists
   what is left exposed.
4. **Most team invariants become stronger than on the Claude side, and three
   things are lost** (section 5.5, 5.6). Stronger: his checkout is unwritable for
   every specialist, the reviewer cannot write at all, the reviewed SHA is bound
   to the merged SHA by code, the push target is built by code, and a PR always
   stops at a prompt. Lost: a headless specialist cannot be approved for anything,
   so it cannot use the network (dependency installs, `terraform plan` against
   real state, `kubectl`, `ssh`); the lead cannot make its own small changes; and
   there is no live view of the team or mid-run steering.
5. **One source for the rules: shared chezmoi partials** (decided). Rule sections
   and role texts render into both tools' files; golden tests keep the Claude
   output byte-identical. The command deny list is not shared; secret paths are
   kept in step by a parity test.
6. **"Latest" on Linux can be integrity-checked but not fully authenticated
   today.** Releases carry a SHA-256 per asset and Sigstore bundles for the Linux
   binaries; OpenAI's installer checks only the SHA-256, and I found no published
   verification identity for the signatures [S25][S26][S27]. The design adds what
   a pin would have given in another form: a new release is adopted only after
   the offline safety probes pass on it.
7. **Findings that differ from the original brief** (unchanged): `codex` is still
   in `packages.yaml` as a Homebrew cask (line 68; 972c155 removed the formula on
   2026-05-09, 2225954 added the cask a day later), so macOS already installs it;
   and `docs/` is not in `.chezmoiignore`, so this file deploys to `~/docs/`.

## 1. What Codex supports today

From a primary source unless marked. Unconfirmed items are in section 9.

| Area | Finding | Source |
|---|---|---|
| Docs location | `developers.openai.com/codex/*` 308-redirects to `learn.chatgpt.com/docs/*` | observed 2026-12-05 |
| Config | `~/.codex/config.toml` (`CODEX_HOME` moves it). Layers, lowest first: user config, profile file, trusted project `.codex/config.toml`, CLI `-c`/flags | [S2] |
| Profiles | One file per profile, `~/.codex/<name>.config.toml`, top-level keys, selected with `--profile/-p`. Since 0.134.0 `[profiles.x]` tables are no longer read | [S2][S14] |
| Instructions | `~/.codex/AGENTS.md`, then one file per directory from the project root to cwd, concatenated, later wins; 32 KiB cap (`project_doc_max_bytes`). `developer_instructions` (string) is injected before `AGENTS.md` | [S3][S4] |
| Sandbox | `read-only`, `workspace-write`, `danger-full-access`. In `workspace-write`, `.git` (including a linked worktree's resolved gitdir), `.codex`, `.agents`, `.aws` under a writable root are read-only and the network is off. macOS Seatbelt; Linux `bwrap` + seccomp | [S8][S10] |
| Approvals | `approval_policy`: `on-request`, `never`, `granular`. `approvals_reviewer`: `user` or `auto_review` | [S1][S8] |
| Permission profiles (**beta**) | `[permissions.<name>]`: `extends`, `filesystem` entries `read`/`write`/`deny`, `network`. Selected by `default_permissions`. **Ignored if `sandbox_mode` or `--sandbox` appears in any layer** | [S1][S9] |
| Command rules (**experimental**) | Starlark `prefix_rule(pattern, decision, justification, match, not_match)` in `~/.codex/rules/*.rules`. `allow` (run **outside the sandbox** without asking), `prompt`, `forbidden`; strictest match wins. The first pattern token may be an absolute path. A `bash -lc` chain of plain words is split and each command judged; a script with redirection, substitution, variables or globs is judged as one opaque command | [S5][S6] |
| Non-interactive | `codex exec`: prompt as argument or stdin; "by default ... runs in a read-only sandbox"; final message on stdout, `-o` to a file, `--json` events, `--output-schema`; `codex exec resume <id>` reuses directory and sandbox. A run that cannot surface an approval fails that action | [S12][S24] |
| Hooks | On by default; no worktree or cwd event; a changed hook file is **skipped until re-trusted** through `/hooks` | [S11] |
| Subagents | `~/.codex/agents/<name>.toml` (`name`, `description`, `developer_instructions`, optional `model`, effort). They inherit the parent's sandbox and approvals; `sandbox_mode` in an agent file does not override. "Custom agent instructions can ask an agent to avoid edits, but they don't create a separate read-only sandbox." | [S12] |
| Skills | `~/.agents/skills/<name>/SKILL.md`; invoked as `$name` or implicitly | [S13] |
| Worktrees | `--worktree` is a boolean; managed worktrees in `$CODEX_HOME/worktrees`, detached HEAD, 15 most recent kept | [S14][S15] |
| TUI | `tui.status_line`, `tui.terminal_title` take built-in item ids; `tui.notifications` | [S1][S3] |
| Auth | `codex login` (ChatGPT), `--with-api-key`, `--device-auth`. `~/.codex/auth.json` is plaintext unless `cli_auth_credentials_store` selects the keyring. `codex exec` reuses the saved login | [S16][S24] |
| Managed floor | `/etc/codex/requirements.toml` constrains user config | [S17] |
| Install | Official installer, `npm`, `brew install --cask codex`, or release assets `codex-<triple>.tar.gz` (`x86_64`/`aarch64` `unknown-linux-musl`, both Apple triples) | [S19][S21] |
| Release integrity | Each release asset has a `digest: sha256:...` in the GitHub API. The installer checks a `codex-package_SHA256SUMS` file against that digest and the archive against the file; it checks no signature. Linux binaries have `codex-<triple>.sigstore` bundles signed keyless by `cosign` in CI | [S25][S26][S27] |

## 2. Mapping: Claude setup to Codex

D = maps directly, C = maps with changes, N = no equivalent (and what replaces it).

| Claude piece | Codex | |
|---|---|---|
| `~/.claude/CLAUDE.md` | `~/.codex/AGENTS.md`: shared sections from the same partials, intro and **Git** section written for Codex | C |
| Repo `AGENTS.md` / `CLAUDE.md` | Read natively; `project_doc_fallback_filenames = ["CLAUDE.md"]` | D |
| `regulated: false` marker | The lookup is three git commands; `crew` runs them (`crew regulated`) instead of the lead reading prose | C, now code |
| `defaultMode: auto` | `approval_policy = "on-request"`, reviewer `user` (D3), plus the sandbox | C |
| `permissions.allow` (71 `Bash(...)` prefixes, `Edit(**)`, `Read(**)`) | Nearly all unnecessary: nothing inside the workspace asks. `allow` rules only for `git add`/`commit`/`fetch`, read-only `gh`, and the `crew` verbs | C, inverted |
| `permissions.ask` (16) | `prompt` rules; all of them also stop at the sandbox | D |
| `permissions.deny`, prefix-shaped, 28 of 81 command entries | `forbidden` rules | D |
| `permissions.deny`, glob-in-the-middle, 53 of 81 (`git push *--force*`, `git -C * push *`, `gh api *--method PUT*`) | **No rule can say this.** Replaced by: raw `git push` forbidden, the only push path is `crew push`, `gh api` always asks, and every other spelling falls to the network-off sandbox | N, backstopped |
| `deny` on `Read(...)` of secrets (15) and `Edit(./.env*)` (2) | `deny` entries in the permission profiles; applies to shell reads too | C, stronger, beta |
| `deny` on `Edit(~/.claude/**)` (9 entries, now including `mods/**`) | Sandbox: `~/.claude` and `~/.codex` are outside every writable root | D, stronger |
| Hook `title.py` | `tui.terminal_title = ["spinner", "project", "git-branch"]` | C |
| Hook `printf '\a'` on Stop | `tui.notifications` | D |
| Hooks `WorktreeCreate` / `WorktreeRemove` | None. `crew codex start` creates the workspace before Codex runs | N, replaced |
| Hook `SubagentStop` (`crew hook-stop`) | `crew`'s supervisor commits leftovers when its `codex exec` child exits | N, replaced |
| `statusLine` script | `tui.status_line`, built-in items only | C |
| `agent-row` mod (`CLAUDE_CODE_PLUGIN_DIRS`, was `subagentStatusLine`) | No UI hook for custom rows. `crew codex status` lists running specialists; `/subagents` covers native ones | N |
| `"agent": "orchestrator"` | No way to start Codex *as* a named agent [S12]. The base config carries the orchestrator text, so plain `codex` is the lead | C |
| `"model"`, `effortLevel`; `agents/*.md` `model`, `effort` | `model` unset, `model_reasoning_effort` per profile (D6) | D |
| `agents/*.md` `tools`, `disallowedTools` | No tool lists. Read-only roles run under the read-only permission profile | C, stronger |
| `agents/*.md` `isolation: worktree` | `crew codex start` | N, replaced |
| `agents/*.md` `memory: user` | None; Codex memories are global, kept off | N |
| Orchestrator: routing, delegation | The same text; delegation is `crew codex start` / `wait` | C |
| Orchestrator: security gate | `crew review` (a read-only reviewer process) and `crew integrate`, which refuses a branch with no verdict | C, binding now code |
| Orchestrator: integrate, push, PR | `crew integrate`, `crew push`, `crew pr` | C |
| Orchestrator: small changes it makes itself | Not available: the lead cannot write. It launches `craft-engineer` | N |
| `solo` | `codex -p solo`. It does not push: raw `git push` is forbidden for everyone and `crew push` is the lead's | C |
| `crew list / path / diff / clean` | Unchanged | D |
| `/crew` | Skill `~/.agents/skills/crew/SKILL.md` | C |
| No AI attribution | `commit_attribution = ""` plus the written rule | D, key partly confirmed |
| Notion MCP | `[mcp_servers.notion]`, later if wanted | C |

## 3. Safety posture

### 3.1 The principle

```
approval_policy     = "on-request"
approvals_reviewer  = "user"
default_permissions = "envious-lead"    # plain `codex`: the lead
```

| Permission profile | Used by | Writes | Network | Secrets |
|---|---|---|---|---|
| `envious-lead` | the lead (base config) | only the briefs directory (5.4) | off | denied |
| `envious-read` | `security-reviewer`, `incident-responder` | nothing | off | denied |
| `envious-write` | worktree specialists (rooted at their workspace), `spike-engineer` and `solo` (rooted at their directory) | the workspace, not `.git` | off | denied |

No profile turns the network on or makes `.git` writable. No layer sets
`sandbox_mode` and nothing passes `--sandbox`: either one silently drops the
permission profile and its deny entries [S9].

An agent has exactly three ways to affect anything outside its sandbox:

1. **A `crew` verb** allowed by rule (table in 5.3). It runs unsandboxed, so it is
   written to accept only names and validate everything else itself.
2. **A handful of narrow `allow` rules**: `git add`, `git commit`, `git fetch`,
   read-only `gh`.
3. **An approval prompt that Cramer answers.**

### 3.2 Why not give the lead the network

| Option | What holds the line | Verdict |
|---|---|---|
| **P1. No network anywhere; `crew push` is the push path (recommended)** | Sandbox for everything else; `crew`'s own checks for the push | The refspec is built by code. Costs: `crew` grows, and its correctness matters |
| P2. Raw `git push` as a `prompt` rule | Cramer reading every push command | Simple, but it asks on every push (he said push without asking) and nothing checks the target |
| P3. A lead profile with network and writable `.git` | Prefix rules only | Every gap in section 2 returns: `git push -u origin main`, `gh -R x pr merge`, `git -C` forms. Rejected |
| P4. P1 with `crew push` as `prompt` | Both | The rollout state until the probes pass (step 3.6), then P1 |

### 3.3 Pushing (D2)

`crew push <name> --deploy-check "<finding>"` is the only push path. It takes no
remote, no refspec and no flags that reach git. Before pushing it checks, and
refuses on any failure:

1. Caller is the lead: `CREW_ROLE` is `orchestrator` or unset at a terminal (5.4).
2. `<name>` matches `^[a-z0-9][a-z0-9._-]{0,60}$`. The target is always
   `refs/heads/cramer/<name>`, so it can never be the base, `main` or `master`.
3. The source is the integration branch `agent/orchestrator/<task>` in
   `<repo>.orchestrator`, clean, and
   `git log --first-parent <his-branch>..HEAD` lists only merge commits made by
   `crew integrate` (orchestrator step 3).
4. `git ls-remote --exit-code --heads origin cramer/<name>` exits 2, or `crew`
   itself pushed that branch for this task. Never `--force`, never `+`.
5. Deploy exception, the mechanical half: if the integration diff touches a CI/CD
   definition (`.github/workflows/`, `Jenkinsfile`, `.circleci/`, `.buildkite/`,
   `atlantis.yaml`, `.gitlab-ci.yml`) it does not push and prints the command for
   Cramer. The other half is the lead's judgement: it must pass `--deploy-check`
   with what it found in the workflow triggers, which `crew` prints and records.

Then it runs `git push origin agent/orchestrator/<task>:refs/heads/cramer/<name>`
and prints the step-4 material: the first-parent log, `git diff --stat`, and his
unpushed commits that rode along.

`crew pr <name>` runs `gh pr create --head cramer/<name> --base <base> --fill` for
a branch `crew` pushed. Its rule is `prompt`, so **every PR is a harness prompt
Cramer answers**. There is no `crew` verb that merges a PR.

**What is a boundary and what is not**

| Threat | Speed bump | Boundary |
|---|---|---|
| Raw `git push` to `main`, force push, remote delete | `forbidden` rule on `git push` | No network in any sandbox. A spelling the rule misses reaches the remote only if Cramer approves the prompt |
| Push to the wrong ref through the allowed path | - | `crew push` builds the refspec; checks 2-4 |
| A specialist pushes or integrates | Rules are global, so its `crew push` is allowed too | Check 1. `CREW_ROLE` is set by Codex from the profile; unsetting it needs `env` or an assignment, which no `allow` rule matches, which puts the command back in the sandbox where it has no network and no writable `.git` |
| A planted `crew` earlier on `PATH` | - | The `allow` rules name the absolute path of `~/.claude/bin/crew`, which no sandbox can write |
| PR merge | `forbidden` on `gh pr merge`; `gh api` prompts | No network; no `crew` verb |
| PR opened without his yes | - | `prompt` rule; and without the rule, no network |
| A push that triggers a deploy | Check 5 (CI definitions changed) | None for "this workflow deploys": the lead's judgement, written |

**Remaining exposure, plainly:**

- **Cramer approving a raw networked command.** Any command can still ask. The
  lead is told never to request approval for a raw `git push` or `gh pr`, and he
  should refuse one.
- **`crew` itself.** A bug in checks 1-5 is a hole. It is a small amount of code
  we own, with tests against a scratch remote (step 3.4). All git calls take argv lists,
  never a shell string.
- **Git hooks.** `crew push` and `git commit` run the repo's hooks unsandboxed. A
  repo whose `core.hooksPath` points into the tree (`pre-commit`, husky) lets
  workspace content run outside the sandbox. Claude has the same exposure with no
  sandbox at all; `security-reviewer` should say whether `crew push` should run
  with hooks disabled.
- **The rule engine.** It is experimental; an open bug skips rules for scripts
  containing `~` or `$HOME` [S7]. A skipped `allow` means a prompt (safe). A
  skipped `forbidden` means the sandbox decides (safe when the command needs the
  network or `.git`, not when it needs neither: `gh auth token`, see V1).
- **What is pushed.** Cramer's own unpushed commits ride along ungated, as today;
  `crew push` lists them.

### 3.4 What enforces each written rule

"Sandbox" is OS-enforced. "crew" is our code. "Prompt" means Cramer answers.
"Rule" is a speed bump. "Written" is instructions only.

| Rule (source) | Codex enforcement | Claude today |
|---|---|---|
| Never merge a PR | Rule; no network, so prompt | deny list (spellings) |
| Push only as `cramer/<name>`, never base, never force | crew; raw pushes: rule, then no network, so prompt | deny list (spellings), written |
| PR needs his yes | Prompt | written (asked in conversation) |
| His checkout is read-only | **Sandbox** for every worktree specialist and for the lead. `.git` is read-only everywhere, so checkout, reset, stash need a prompt. `git add`/`commit` are allowed by rule, so the lead committing what he had staged is prevented only in writing | written |
| Never delete an agent workspace or branch | Sandbox + rule; `crew clean` refuses without a terminal | deny list, written |
| `terraform destroy`, `kubectl delete ns`, `helm uninstall` | Rule; no network, so prompt | deny list (spellings) |
| Database drops, KMS deletion, disabling backups or audit logs | No network, so prompt | written |
| Bulk `rm -rf` | Sandbox confines it to the workspace | allowed, written |
| Prod-context commands need his confirmation | No network, so **every** remote command prompts | written |
| Nothing applied to prod or fleet by an agent | Prompt; `prompt` rules on `terraform apply`, `kubectl apply`, `helm upgrade`, `ssh`. A headless specialist cannot be approved at all | ask list, written |
| No secret reads | **Sandbox** `deny` (beta); `*KEY*`/`*SECRET*`/`*TOKEN*` variables stripped from commands | `Read(...)` deny; written for shell |
| No secrets or PHI in code, commits, logs | Written | written |
| No host modification | Sandbox; `sudo` prompts | ask on `sudo`, written |
| Do not edit the agent rules | Sandbox | deny list |
| Do not work around the controls | Written | written |

### 3.5 Limits to know before trusting it

- **`allow` runs outside the sandbox.** The allow list never contains an
  interpreter or build tool, and the `crew` verbs on it take names, not commands.
- **Approval fatigue.** "Always allow" in the TUI appends to
  `~/.codex/rules/default.rules`, which chezmoi does not manage. A managed
  `forbidden` still wins; the self-test prints what has accumulated.
- **A trusted project can change the posture**: its `.codex/config.toml`, rules
  and hooks load above the profile [S2]. Leave projects untrusted unless you have
  read their `.codex/`.
- **If it breaks:** an unenforceable profile is refused, not ignored [S9]. What
  Codex does when the Linux sandbox cannot start is undocumented beyond "a
  startup warning" [S10]; the self-test fails loudly on it.
- **`codex exec` and profiles.** The docs say exec defaults to a read-only
  sandbox [S24]. Whether a profile's `default_permissions` overrides that without
  `--sandbox` (which would drop the deny entries) is the first thing to probe
  (V13). If it does not, headless specialists cannot write and section 5 needs
  the fallback named there.

### 3.6 Options weighed for the sandbox (unchanged)

| Option | For | Against |
|---|---|---|
| **A. Permission profiles with `deny` (recommended)** | The only mechanical "no secret reads"; three variants share one deny list | Beta; one stray `sandbox_mode` disables it |
| B. Legacy `sandbox_mode` | Stable | Reads unrestricted; the lead's briefs directory needs `writable_roots` |
| C. B plus `/etc/codex/requirements.toml` | User config cannot relax it | `sudo`; deferred (D8) |

Rejected: a `PreToolUse` guard hook. It is the mechanism retired from the Claude
side on 2026-10-20 (3dcda2f), and Codex skips a changed hook until re-trusted.

## 4. Single source of truth (decided: shared partials)

- `.chezmoitemplates/agent-rules/{restrictions,hard-rules,conventions,formatting}.md`
  hold the section bodies, called as
  `{{ template "agent-rules/hard-rules.md" (dict "harness" "claude") }}`. Two
  sentences branch on the harness: the one in **Hard rules** naming the enforcer,
  and the one in **Conventions** saying where the marker lookup lives.
- `dot_claude/CLAUDE.md.tmpl` = today's intro + today's **Git** section + the
  partials. `private_dot_codex/AGENTS.md.tmpl` = a Codex intro + a Codex **Git**
  section + the same partials.
- `.chezmoitemplates/agent-roles/<role>.md` feeds
  `dot_claude/agents/<role>.md.tmpl` and the `developer_instructions` of
  `~/.codex/<role>.config.toml`.
- **The orchestrator is split by heading.** Shared: *The team*, *Routing*, *The
  security gate* (triggers, verdicts, the marker rules), *Reporting back*. Per
  tool: *Working with the team* (Claude: `EnterWorktree`, `git merge`, `git push`,
  `gh pr create`; Codex: the `crew` verbs of 5.3) and *Small changes* (Claude
  only).
- **Done means byte-identical:** every rendered Claude file equals the file at
  the commit before the change.

Options rejected: slicing `CLAUDE.md` by heading from the Codex template
(string-slicing prose); one file for both tools (it names tools Codex lacks); a
generator script (a second templating system); two copies and a drift test.

**The deny list is not shared.** Claude's is globs over a command string; Codex's
is argv prefixes over a default that already blocks the network. Instead one
table of sample commands with the required outcome drives the Codex checks
(appendix B), and a test asserts every `Read(...)` deny in
`dot_claude/settings.json` has a `deny` in the Codex profiles.

**Repo `AGENTS.md`** is appended after the global file, so repo guidance wins. The
global file renders to about 8 KiB; role text travels in `developer_instructions`
and does not count against the 32 KiB cap.

## 5. The team under Codex

### 5.1 The mechanism, and the options

| Option | What it is | Verdict |
|---|---|---|
| **M1. Processes through `crew` (chosen)** | The lead runs `crew` verbs. Each specialist is a headless `codex exec` in its own workspace under its own profile | Keeps workspace isolation, the read-only reviewer and the gate mechanically. Costs live approvals inside specialists |
| M2. Native subagents | `~/.codex/agents/<role>.toml`, spawned by the lead | They write in the lead's directory under the lead's sandbox. With a read-only lead they cannot write at all; with a writable lead they write in his checkout. Not usable for specialists |
| M3. Mix | M1 for every role on the team; native subagents for read-only exploration inside the lead (the built-in `explorer`) | **This is what the design does.** No custom agent files are defined |
| M4. `crew` as an MCP server | The same verbs as MCP tools with per-tool approval modes | Structured arguments and no shell parsing, but a hand-written protocol server to maintain. Hold in reserve if rule matching proves flaky |

### 5.2 A task, end to end

1. Cramer runs `codex` in his checkout. The base config makes it the
   orchestrator: `envious-lead` sandbox, the orchestrator instructions,
   `CREW_ROLE=orchestrator`.
2. The lead picks the role by lane, writes a brief to
   `~/.local/state/crew/briefs/<repo>/<task>.md` (the one place it can write), and
   runs `crew codex start craft-engineer <task> --brief <file>`.
3. `crew` creates `<repo>.craft-engineer.<task>` on `agent/craft-engineer/<task>`
   from the checkout's HEAD, exactly as `hook-create` does, and starts a detached
   supervisor. The supervisor runs
   `codex exec --profile craft-engineer --cd <workspace> -o <report> "<brief>"`,
   and when it exits commits leftovers as `[craft-engineer] <task>` and writes
   the run's status and the branch block.
4. The lead starts other specialists the same way, then `crew codex wait`. It
   reads each report and `crew diff <role>` and summarises.
5. If a branch touches a gate trigger: `crew review <branch>`. A
   `security-reviewer` process under `envious-read` reviews
   `git diff <his-branch>...<sha>` and returns a schema-checked verdict that
   `crew` records against that SHA.
6. `crew integrate <task> <branch>...` merges `--no-ff` in `<repo>.orchestrator`;
   `crew push <name>`; then `crew pr <name>`, which stops at Cramer's prompt.
7. The lead reports once: what changed, gate result, branch blocks, the PR link.

### 5.3 The `crew` verbs

`crew` stays at `~/.claude/bin/crew`. Rules name that absolute path.

| Verb | Rule | Who | Contract |
|---|---|---|---|
| `crew codex start <role> <task> --brief <file>` | allow | lead | Worktree roles: new workspace and branch, base recorded. `spike-engineer`: his checkout. `security-reviewer`, `incident-responder`: his checkout, read-only. Refuses an unknown role, a brief outside the briefs directory, and more than `CREW_MAX_RUNS` (default 4) running. Prints run id `<role>.<task>`, path, branch. Passes no caller-supplied flag to Codex |
| `crew codex resume <run> --brief <file>` | allow | lead | `codex exec resume` in the same workspace: the follow-up path, since a run cannot be steered |
| `crew codex wait [<run>...] [--timeout s]`, `crew codex status` | none | anyone | Read run state. Run inside the sandbox |
| `crew review <branch>` | allow | lead | Reviewer process on `<his-branch>...<tip sha>`; records `{sha, verdict, findings, required_changes}`. Verdicts: `APPROVE`, `APPROVE WITH CHANGES`, `BLOCK` |
| `crew regulated [<rev>]` | none | anyone | The marker lookup from `orchestrator.md`: marker outside fences, last touched by a commit authored and committed by Cramer on the first-parent line. Exit status and the commit |
| `crew integrate <task> <branch>... [--no-gate <branch>=<reason>]` | allow | lead | Orchestrator steps 1-2. Refuses unless `<repo>.orchestrator` is clean and at his branch tip. For each branch: requires an `APPROVE` recorded for its tip, or a waiver with a reason. **No waiver is accepted** for a branch that adds, moves or removes the marker, or whose latest verdict is not `APPROVE`. Merges `--no-ff`, aborts on conflict, checks `HEAD^2` equals the recorded SHA |
| `crew push <name> --deploy-check <text>` | allow (ships as prompt) | lead | Section 3.3 |
| `crew pr <name> [--base <b>]` | **prompt** | lead | `gh pr create` for a branch `crew` pushed |
| `crew codex <role> [task...]` | none | Cramer, at a terminal | The interactive specialist from revision 1: same workspace, a TUI session he can approve things in. Refuses without a terminal or when `CREW_ROLE` is set |
| `crew list / path / diff` | none | anyone | Unchanged |
| `crew clean` | forbidden | Cramer | Unchanged; refuses without a terminal |

Workspace creation is taken out of `create_workspace` into one function both the
hook and `crew codex` call: naming, `free_task`, the lock and base tracking are
not duplicated. The Claude orchestrator could later use `integrate` and `push`
too; that is not proposed here.

### 5.4 State, and who can write it

| Path | Holds | Writable by |
|---|---|---|
| `~/.local/state/crew/briefs/<repo>/` | Briefs the lead writes | the lead's sandbox only |
| `<main>/.git/crew/runs/<run>/` | A copy of the brief, the report, status, the event log | `crew` only: `.git` is read-only in every sandbox |
| `<main>/.git/crew/gate/<sha>.json` | Verdicts | `crew` only |
| `<main>/.git/crew/pushes.json` | What `crew` pushed, for which task | `crew` only |

Gate records live under `.git` so that no agent can forge one: only an
unsandboxed `crew` verb can write there. `crew.lock` is already in that directory.

`CREW_ROLE` is set by each profile through `shell_environment_policy.set`:
`orchestrator` in the base config, the role name in each role profile, `solo` in
solo's. Lead-only verbs refuse any other value.

### 5.5 Each invariant: enforced or written

| Invariant (from `orchestrator.md` and `CLAUDE.md`) | Under Codex | Enforced by |
|---|---|---|
| The orchestrator routes and does not do specialists' work | The lead cannot write files | **Sandbox** (written if D4 goes the other way) |
| Each specialist: own workspace, own `agent/<role>/<task>` branch, cut from his current branch, new per invocation | `crew codex start` | **crew** |
| Specialists never touch his checkout | Workspace is the only writable root | **Sandbox** (written on the Claude side) |
| `spike-engineer` works in his checkout but never switches, resets, stashes, merges | Checkout writable, `.git` not | **Sandbox**, except add/commit (rule) |
| `security-reviewer` and `incident-responder` are read-only | `envious-read` | **Sandbox** (a tool list on the Claude side) |
| The reviewer is not the author | A separate process with its own context | **crew** |
| Gate before integration when a trigger is touched | `crew integrate` wants a verdict or a stated waiver | **Written** for "does a trigger apply"; the waiver is recorded and reported |
| A marker change always goes through the gate | `crew integrate` computes both trigger checks | **crew** |
| No integration on `BLOCK` or `APPROVE WITH CHANGES` | Refused | **crew** |
| What is merged is what was reviewed | Verdict keyed by SHA; `HEAD^2` check | **crew** (a written step on the Claude side) |
| Integration branch holds merge commits only, `--no-ff` | `crew integrate`; `crew push` re-checks | **crew** |
| Only the lead integrates and pushes | `CREW_ROLE`, and no other path has the network | **crew + sandbox**, resting on V15 |
| Push only to `origin`, only `cramer/<name>`, never the base, never force | Refspec built by `crew` | **crew**; raw pushes: rule, then sandbox, then prompt |
| Push-target and first-parent checks | `crew push` | **crew** |
| Deploy exception | CI-definition changes hold the push | **crew** for that half; **written** for judging the triggers |
| A PR needs his yes each time | `prompt` rule on `crew pr` | **Prompt** |
| Never merge a PR | No verb; rule; no network | **Sandbox + prompt** |
| Agent branches stay local | Only the integration branch is ever pushed | **crew** |
| Never merge main into an agent branch | A merge writes `.git`, so it prompts | **Prompt**; the rule itself is written |
| Never delete a workspace or `agent/` branch | Sandbox, rule, `crew clean` at a terminal only | **Sandbox** |
| Hand-off ends with the branch block | Written by the supervisor | **crew** |
| Leftovers are committed when an agent stops | Supervisor | **crew** |
| Incidents first; design before code; pick the right coder; one consolidated summary; verify or attribute a specialist's claims | Orchestrator text | **Written** |
| No secrets, no PHI in what is written | Text | **Written** |

### 5.6 What he loses relative to the Claude team

1. **Nothing can be approved inside a specialist.** A headless run that needs an
   approval fails that action [S12]. With the network off that means no
   dependency install, no `terraform plan` against real state, no `kubectl`, no
   `ssh`, no `docker pull`. This hits `infra-engineer` and `hardware-engineer`
   hardest. Substitutes: the specialist reports the exact command it could not
   run and the lead asks Cramer to approve it from the lead session; or Cramer
   runs that role interactively (`crew codex <role> <task>`); later, a registry
   allow-list in `envious-write` covers package installs (phase 4).
2. **`incident-responder` asks before every remote read.** Correct under "prod
   needs my confirmation", slow in a live incident. Use the Claude team, or the
   interactive form, for incidents.
3. **The lead's small changes.** Every change, however small, is a
   `craft-engineer` launch.
4. **No live view and no steering.** No agent rows; `crew codex status` and the
   run's log instead. A follow-up is `crew codex resume`, after the run ends.
5. **Advance PR approval** ("push and open the PR when the gate passes") becomes a
   keypress at the prompt: the prompt cannot be pre-answered (N3).
6. **Agent memory** (`memory: user`): none.
7. **`solo` does not push** (section 2).
8. **Cost.** Each specialist is a full Codex session.

**Truly impossible today:** a specialist that is both isolated and able to ask
Cramer something mid-run. Isolation needs a separate process; a separate headless
process has no one to ask. The closest substitute is the interactive form above,
which Cramer drives himself.

### 5.7 If D4 goes the other way

If plain `codex` gets `envious-write` in his checkout instead of `envious-lead`:
the lead can edit files there, so "the orchestrator does not do specialists'
work" and "none is made in my checkout" become written rules for the lead, as on
the Claude side. Nothing else changes: specialists, reviewer, gate, `crew`
verbs and the push path are the same, because none of them relied on the lead's
sandbox. Zed's `codex-acp` agent uses the base config either way; with the
read-only lead it asks before every edit.

## 6. Layout and packaging

### 6.1 Files

| Source | Deployed | Phase |
|---|---|---|
| `.chezmoitemplates/agent-rules/*.md` | (partials) | 1 |
| `dot_claude/CLAUDE.md.tmpl` (renamed) | `~/.claude/CLAUDE.md`, unchanged | 1 |
| `private_dot_codex/AGENTS.md.tmpl` | `~/.codex/AGENTS.md` | 1 |
| `.chezmoitemplates/codex/config.toml` | (partial: managed keys, commented TOML) | 1 |
| `private_dot_codex/modify_private_config.toml` | `~/.codex/config.toml` | 1 |
| `private_dot_codex/solo.config.toml.tmpl` | `~/.codex/solo.config.toml` | 1 |
| `private_dot_codex/rules/envious.rules.tmpl` | `~/.codex/rules/envious.rules` | 1 |
| `.chezmoidata/agent-secrets.yaml` | (data: secret paths for the permission profiles) | 1 |
| `.chezmoiscripts/run_after_install-codex.sh.tmpl` | Linux: `~/.local/share/codex/<version>/`, `~/.local/bin/codex` | 1 |
| `.chezmoiscripts/run_after_codex-selftest.sh.tmpl` | (runs when config or Codex version changed) | 1 |
| `tests/codex-config-test.py`, `tests/agent-rules-test.py`, `tests/agent-command-intents.tsv` | (repo only) | 1 |
| `.chezmoitemplates/agent-roles/*.md`, `dot_claude/agents/*.md.tmpl` | `~/.claude/agents/*.md`, unchanged | 2 |
| `private_dot_codex/<role>.config.toml.tmpl` (7 roles) | `~/.codex/<role>.config.toml` | 2 |
| `dot_claude/bin/executable_crew` (+ verbs of 5.3) | `~/.claude/bin/crew` | 2, 3 |
| `tests/crew-codex-test.py`, `tests/crew-push-test.py` | (repo only) | 2, 3 |
| `dot_agents/skills/crew/SKILL.md` | `~/.agents/skills/crew/SKILL.md` | 4 |

- **`private_dot_codex`**: `~/.codex` holds `auth.json`; the directory is 0700.
  `auth.json`, `history.jsonl`, `sessions/` and `rules/default.rules` are never
  in the source.
- **`config.toml` is written by Codex too** (trust entries, `/statusline`
  choices). The target is a chezmoi modify template [S23]: render the managed
  partial, parse it, copy `[projects]` from the existing file, write the result.
  Managed keys always win. Checked on chezmoi 2.74.1 (`fromToml`, `toToml`,
  nested tables, empty input). Fallback: a plain managed file and chezmoi's
  overwrite prompt.
- **The rules file is a template** only so the `crew` rules can name
  `{{ .chezmoi.homeDir }}/.claude/bin/crew`.
- **Rollback:** revert the merge and add `.codex/AGENTS.md`, `.codex/config.toml`,
  `.codex/*.config.toml`, `.codex/rules/envious.rules`, `.agents/skills/crew` to
  `.chezmoiremove`. `crew`'s new verbs are inert without the rules. On Linux,
  `rm ~/.local/bin/codex` and `~/.local/share/codex`.

### 6.2 Installing the latest release (D7)

**What I could confirm about integrity**

- Every release asset has a SHA-256 in GitHub's release metadata [S27].
- OpenAI's installer resolves "latest", downloads `codex-package_SHA256SUMS`,
  checks that file against the metadata digest and the archive against the file,
  and stops on a mismatch or a missing digest. It checks no signature [S25].
- Linux binaries come with a Sigstore bundle, `codex-<triple>.sigstore`, signed
  keyless by `cosign` in the release workflow [S26][S27]. **I found no documented
  way to verify it:** no published certificate identity or issuer. The identity
  is derivable from a real bundle but has to be confirmed first (V16).

So "latest" can be checked for **integrity** (the bytes are what GitHub recorded)
today, and for **authenticity** (built by OpenAI's CI) only once V16 is answered
and `cosign` is installed (N5). The digest and the binary come from the same
origin, so the SHA-256 alone does not protect against a compromised release.

**Design: `run_after_install-codex.sh.tmpl`, Linux only, every `chezmoi apply`**

1. Ask the GitHub releases API for the latest release. Offline or rate-limited:
   keep the current version, print one line, exit 0.
2. Already installed: stop.
3. Download `codex-<triple>.tar.gz`; require its SHA-256 to equal the API digest.
   No digest, no install.
4. If `cosign` is on `PATH`, verify the binary against its `.sigstore` bundle
   with the identity pinned to `openai/codex`'s release workflow; a failure
   refuses the release. Without `cosign`, print "signature not checked".
5. Unpack to `~/.local/share/codex/<version>/`. Run the **offline safety probes**
   with that binary against the deployed config: the rule table through
   `codex execpolicy check`, and the sandbox probes (step 1.4).
6. Probes pass: point `~/.local/bin/codex` at the new version, keep the previous
   two. Probes fail: leave the current version in place and fail loudly, naming
   the probe.

It does not use OpenAI's installer, which can append a `PATH` block to a shell
profile and records an auto-update marker [S25]: both are host changes outside
chezmoi. `check_for_update_on_startup = false`; `make codex-update` runs the
script on demand.

**macOS:** the cask stays. Homebrew checks the cask's own SHA-256. There is no
rollback; the self-test re-runs its probes when `codex --version` changes.

**What is lost against a pin**

- Reproducibility: two machines, or one machine on two days, can run different
  versions.
- A release can change rule or sandbox behaviour under him. The probe gate
  catches what the probes cover and nothing else; the probes that need a login
  (section 9) do not run in the installer.
- Trust is placed in the origin at install time, on every release, instead of
  once at pin time.

Nearest safer option if this bites: keep "latest" but pin by hand for a while by
setting `packages.codex.hold: "<version>"`, which the script honours.

**Prerequisites:** add `bubblewrap` to the apt list [S10]. On Ubuntu 24.04 (the
floor from tooling-review decision 12) `bwrap` also needs an AppArmor profile
loaded with `sudo`; the self-test detects that and prints the documented
commands for Cramer rather than running them.

### 6.3 What is cheap to change later, and what is not

- **Cheap:** any rule, the secret-path list, effort levels, D4, `crew push` from
  `prompt` to `allow`, `CREW_MAX_RUNS`.
- **Expensive:** the partial layout once the Claude files render from it; the
  profile names, which are the role names; the `<repo>.<role>.<task>` /
  `agent/<role>/<task>` naming shared by both tools; the `crew` verb names and
  the layout under `.git/crew/`, once the orchestrator text and records depend on
  them.
- **A template error fails closed:** a missing partial or a TOML error stops
  `chezmoi apply` at that file and the previous `~/.codex/config.toml` stays.

## 7. Build plan for craft-engineer

**Before step 1:** `security-reviewer` reviews this document. It defines agent
permissions, a push path, secret-path handling, credential storage and a software
install route. Phases 2 and 3 change `crew` and the agent texts and go through the
gate again as code. Nothing here needs `infra-engineer`.

### Phase 1: one safe agent

| Step | Work | Done when |
|---|---|---|
| 1.1 | Rule partials; `CLAUDE.md` to `CLAUDE.md.tmpl`; the Claude self-test's hash line follows | `tests/agent-rules-test.py`: rendered `CLAUDE.md` equals `git show <base>:dot_claude/CLAUDE.md` byte for byte (skipped with a notice without chezmoi, as `title-test.py` does) |
| 1.2 | `bubblewrap`; `install-codex` | Tests in the style of `nerd-font-test.py` against a local fake release: digest mismatch refuses; missing digest refuses; offline keeps the current version; failing probes keep the current version; passing probes switch the link; macOS renders empty |
| 1.3 | `AGENTS.md.tmpl`, managed config, modify template, three permission profiles, `solo` profile, rules, `agent-secrets.yaml`; repo `AGENTS.md` layout entry | `tests/codex-config-test.py` (below) |
| 1.4 | Self-test script; `make test`, `make codex-selftest`, `make codex-update` | below |
| 1.5 | Probes V1-V12 on a logged-in machine; results appended here | Every probe answered. A "no" on V1, V3, V4 or V6 returns to design |

`tests/codex-config-test.py`, on the source tree, no Codex needed: the managed
config and every profile parse; `approval_policy` is `on-request` and the
reviewer `user`; **no layer contains `sandbox_mode`**; no profile enables the
network or names `danger-full-access`; `memories`, `hooks`, analytics, feedback
are off; the modify template keeps only `[projects]` from an empty, a normal and
a hostile input; every `Read(...)` deny in `settings.json` has a `deny` in all
three profiles; every rule has a justification and every non-`allow` rule a
`match`; no `allow` starts with an interpreter or build tool; the rendered
`AGENTS.md` has the four shared sections, no Claude-only tool names, is under
16 KiB and holds nothing shaped like a key.

Self-test (`OKAY`/`FAIL`; one `SKIP` and exit 0 without Codex): version at or
above the floor; `bwrap` present on Linux; the rule table through
`codex execpolicy check`; sandbox probes under each permission profile in a temp
directory with decoys (write outside fails, denied read fails, outbound
connection fails, write inside succeeds); `~/.codex` is 0700; `allow` lines in
`rules/default.rules` printed as a notice.

### Phase 2: specialists

| Step | Work | Done when |
|---|---|---|
| 2.1 | Role partials; `dot_claude/agents/<role>.md.tmpl` for the seven specialists and `solo` | Golden test: eight rendered files byte-identical |
| 2.2 | Seven role profiles (`developer_instructions` via `toJson`, effort, permission profile, `CREW_ROLE`) | Each parses; instructions equal the rendered partial; reviewer and responder use `envious-read` |
| 2.3 | `crew codex` (interactive), `start`, `resume`, `wait`, `status`; the supervisor; `.git/crew/runs/` | `tests/crew-codex-test.py`, scratch repos and a stub `codex`: names, base, one workspace per run, leftovers committed, branch block, cap on runs, refused roles and briefs, no flag passthrough, role check; the Claude crew self-test still passes |
| 2.4 | Probes V13-V15, V17, V18 | Headless specialist writes in its workspace with deny entries intact; an approval-needed action fails closed; the lead can write a brief |

### Phase 3: the lead, the gate, the push

| Step | Work | Done when |
|---|---|---|
| 3.1 | Split `orchestrator.md` into shared and per-tool partials; `orchestrator.md.tmpl` | Golden test: byte-identical |
| 3.2 | Base config becomes the lead: `envious-lead`, orchestrator instructions, `CREW_ROLE` | Config test: the lead profile writes only the briefs directory |
| 3.3 | `crew regulated`, `crew review`, `crew integrate` | Scratch-repo tests: marker lookup matches the four cases in `orchestrator.md` (no marker, fenced, agent's commit, his commit); integrate refuses a dirty or stale integration workspace, a missing verdict, `BLOCK`, a waived marker change, a conflict; `HEAD^2` equals the reviewed SHA |
| 3.4 | `crew push`, `crew pr`; rules for the verbs, `crew push` as `prompt` | `tests/crew-push-test.py`, a bare repo as `origin` and a stub `gh`: only `cramer/<name>` is ever created; refused: bad name, existing branch, non-merge commit on the first-parent line, CI definition changed, missing `--deploy-check`, a non-lead `CREW_ROLE`, any extra argument; nothing is force-pushed |
| 3.5 | `security-reviewer` on the `crew` diff | APPROVE |
| 3.6 | A week of use with `crew push` as `prompt`; probes clean | Flip `crew push` to `allow` (N2) |

### Phase 4: niceties, each optional

`$crew` skill; `tui.status_line`; fish completions; Notion MCP; a registry
allow-list (`features.network_proxy`, `network.domains` [S9]) so headless installs
work; `cosign` verification (N5); `/etc/codex/requirements.toml` (D8); `crew` as
an MCP server (M4).

**First task for craft-engineer:** step 1.1, on its own branch. It changes
nothing a user can see and everything else builds on it.

## 8. Decisions

**Answered** (see the table at the top): D0 yes, D1 the team, D2 push through the
lead, D3 him, D5 yes, D6 ok, D7 latest, D8 deferred.

**Still open**

| # | Decision | Recommendation | Consequence of the alternative |
|---|---|---|---|
| D4 | Plain `codex` in his checkout: read-only lead or workspace-write | Read-only | Section 5.7 |
| N1 | Which sign-in Codex uses for Queue work (ChatGPT workspace or API key); retention follows the account [S16] | Say which, so `AGENTS.md` can name it | None for the config; not a blocker |
| N2 | `crew push` ships as a `prompt` for the first week, then `allow` | Yes | Straight to `allow`: his stated rule from day one, resting on an experimental rule engine and new code before either has been watched |
| N3 | Under Codex every PR is a prompt; an advance yes becomes a keypress | Accept | `crew pr` as `allow` and the yes asked in conversation: parity with Claude, and nothing mechanical stops a PR being opened |
| N4 | May the lead waive the gate with a stated reason when it judges no trigger applies? | Yes: parity with the Claude orchestrator; the waiver is recorded and reported | Always review in a regulated repo: the last written step of the gate becomes mechanical, at the cost of a reviewer run per branch |
| N5 | Add `cosign` to `packages.yaml` so release signatures are verified | Yes, once V16 confirms the identity | Integrity only: the SHA-256 from the same origin as the binary |
| N6 | Is `docs/` meant to deploy to `~/docs`? | Not Codex-specific; if not, `docs` goes in `.chezmoiignore` and `.chezmoiremove` | - |

## 9. Risks, and what to verify on a logged-in machine

**Risks**

1. **Experimental and beta foundations**: rules [S5], permission profiles [S9],
   `execpolicy check` [S14]. Mitigation: the probe gate on every new release.
2. **No pin.** A release lands whenever `chezmoi apply` runs (6.2).
3. **`crew` is now part of the safety boundary.** Its push and gate checks need
   the review and tests a guard would get.
4. **Headless specialists that cannot use the network** may make the team less
   useful than hoped for infra and hardware work (5.6).
5. **Rule bypass by unparseable scripts** [S5][S7]. The design does not rest on
   `forbidden` rules.
6. **Unsandboxed hooks** through `git commit` and `crew push` (3.3).
7. **Transcripts on disk**: `~/.codex/history.jsonl`, session files, and now
   `.git/crew/runs/` hold what agents read and wrote. No secrets or PHI belong in
   a brief.
8. **Two leads, one integration workspace.** A Claude and a Codex orchestrator in
   one repo share `<repo>.orchestrator`; `crew integrate`'s clean-and-at-tip
   check stops the second one.
9. **Templating the Claude files**: the golden tests are the guard.

**Probes.** V1-V12 are from revision 1; V13-V18 are new.

| # | Question | Why it matters |
|---|---|---|
| V1 | Does `forbidden` stop a command that needs neither network nor `.git` (`gh auth token`)? | Otherwise those rows are written-only |
| V2 | Does a `prompt` rule always reach the user under `on-request`? | `crew pr`, the ask list |
| V3 | An unparseable script hiding a forbidden command: does it stop at the sandbox? | The backstop |
| V4 | Permission-profile `deny`: enforced for shell reads and `apply_patch`, Linux and macOS? `codex sandbox` syntax for a named profile | Secret reads; the offline probes |
| V5 | In a linked worktree, does `git commit` fail in the sandbox and pass through the `allow` rule? | Checkpoint commits |
| V6 | Linux sandbox cannot start: refuse, or run unsandboxed? | Fail-open risk |
| V7 | Does a new workspace path raise a trust prompt (interactive) or block (`exec`)? What does Codex write to `config.toml`? | Headless starts; the modify template |
| V8 | Size limit on `developer_instructions` (the orchestrator text is about 14 KiB) | The lead |
| V9 | Is the Docker socket reachable from the sandbox? | Sandbox escape |
| V10 | Is a keyring available on his Linux and WSL machines? | `auth.json` in plaintext otherwise |
| V11 | `commit_attribution`: seen only in a search-result summary | Git rule 5 |
| V12 | What a syntax error in a `.rules` file does at startup | Fail-open risk |
| V13 | Does `codex exec --profile <role>` honour the profile's `default_permissions`, or stay read-only unless `--sandbox` is passed (which would drop the deny entries)? | **The team.** Fallback: `-c default_permissions=...` on the command line; if neither works, specialists run under legacy `workspace-write` and secret reads become written |
| V14 | Does an `allow` rule match an absolute-path first token, and is a chain with one unmatched command kept in the sandbox as a whole? | The `crew` verbs |
| V15 | Does `shell_environment_policy.set` from a profile reach every command, and can a tool call override the environment or working directory? | The lead-only check |
| V16 | The certificate identity and issuer in a real `codex-<triple>.sigstore` bundle; does `cosign verify-blob` pass against the unpacked binary? | N5 |
| V17 | A headless run needing approval: does the action fail and the run continue or exit, with what status? Does it ever hang? | Supervisor design |
| V18 | Can the lead's file-edit tool write to an absolute path outside the workspace that its profile grants? | Briefs. Fallback: the brief as one quoted argument |

Also unconfirmed: whether custom prompts still exist (the design uses a skill);
the full `tui.status_line` id list; whether `/etc/codex/requirements.toml` is
honoured outside an enterprise deployment; whether Zed's `codex-acp` reads
`~/.codex/config.toml`; whether the release asset list contains
`codex-package_SHA256SUMS` (named by the installer; the listing I could read was
truncated).

## 10. Appendices: drafts

**Drafts. Not validated against a running Codex. No secrets, no real hosts.**

### A. Managed config (`.chezmoitemplates/codex/config.toml`)

```toml
# DRAFT. Never add sandbox_mode or [sandbox_workspace_write]: either one switches
# Codex back to the legacy sandbox and drops every deny below.
approval_policy     = "on-request"
approvals_reviewer  = "user"
default_permissions = "envious-lead"
model_reasoning_effort = "medium"
project_doc_fallback_filenames = ["CLAUDE.md"]
commit_attribution  = ""
web_search          = "cached"
cli_auth_credentials_store = "auto"
check_for_update_on_startup = false
developer_instructions = """<the orchestrator text, Codex variant (phase 3)>"""

[features]
memories = false
hooks    = false

[analytics]
enabled = false

[feedback]
enabled = false

[shell_environment_policy]
inherit = "all"
ignore_default_excludes = false     # drop *KEY*, *SECRET*, *TOKEN* from commands
set = { CREW_ROLE = "orchestrator" }

[tui]
notifications       = ["agent-turn-complete", "approval-requested"]
notification_method = "auto"
terminal_title      = ["spinner", "project", "git-branch"]

[permissions.envious-read]
description = "Read everything but secrets, write nothing, no network."
extends = ":read-only"

[permissions.envious-read.network]
enabled = false

[permissions.envious-read.filesystem]
# rendered from .chezmoidata/agent-secrets.yaml, identical in all three profiles
"~/.ssh" = "deny"
"~/.gnupg" = "deny"
"~/.aws" = "deny"
"~/.azure" = "deny"
"~/.kube/config" = "deny"
"~/.config/gh" = "deny"
"~/.config/gcloud" = "deny"
"~/.docker/config.json" = "deny"
"~/.netrc" = "deny"
"~/.databrickscfg" = "deny"
"~/.terraform.d/credentials.tfrc.json" = "deny"
"~/.codex/auth.json" = "deny"

[permissions.envious-read.filesystem.":workspace_roots"]
"**/.env" = "deny"
"**/.env.*" = "deny"
"**/*.pem" = "deny"
"**/*.key" = "deny"
"**/id_rsa*" = "deny"
"**/id_ed25519*" = "deny"
"**/.mise.local.toml" = "deny"
"**/*mise*.local.toml" = "deny"

[permissions.envious-lead]
description = "The lead: envious-read plus its briefs directory."
extends = "envious-read"

[permissions.envious-lead.filesystem]
"~/.local/state/crew/briefs" = "write"

[permissions.envious-write]
description = "Write inside the workspace only, no network, no secrets."
extends = ":workspace"
# ...same network table and the same two deny tables, plus:
# [permissions.envious-write.filesystem]
# "~/.claude" = "read"      # stays read-only even if $HOME is the workspace
```

A role profile, `~/.codex/craft-engineer.config.toml`:

```toml
# DRAFT
default_permissions    = "envious-write"
model_reasoning_effort = "medium"
developer_instructions = """<the craft-engineer text, Codex variant>"""

[shell_environment_policy]
set = { CREW_ROLE = "craft-engineer" }
```

### B. Rules (`private_dot_codex/rules/envious.rules.tmpl`)

`CREW` below stands for the rendered absolute path of `~/.claude/bin/crew`.

```python
# DRAFT. A speed bump that routes commands. The sandbox is the boundary.

# the team's exits from the sandbox: names in, validation inside crew
prefix_rule(pattern = [CREW, "codex", ["start", "resume"]], decision = "allow",
    justification = "Launches a sandboxed specialist; crew validates role and brief.")
prefix_rule(pattern = [CREW, ["review", "integrate"]], decision = "allow",
    justification = "The gate and the --no-ff merge, in the orchestrator workspace.")
prefix_rule(pattern = [CREW, "push"], decision = "prompt",   # "allow" after step 3.6
    justification = "crew builds the refspec: origin, cramer/<name>, never the base.")
prefix_rule(pattern = [CREW, "pr"], decision = "prompt",
    justification = "Opening a PR needs Cramer's yes, every time.")
prefix_rule(pattern = [CREW, "clean"], decision = "forbidden",
    justification = "Workspaces are never deleted by an agent.")

# never
prefix_rule(pattern = ["git", "push"], decision = "forbidden",
    justification = "The only push path is crew push, and it is the lead's.",
    match = ["git push", "git push origin main", "git push --force"])
prefix_rule(pattern = ["gh", "pr", ["merge", "create"]], decision = "forbidden",
    justification = "Merging is Cramer's alone. Opening goes through crew pr.",
    match = ["gh pr merge 12 --squash"], not_match = ["gh pr view 12"])
prefix_rule(pattern = ["gh", "auth", "token"], decision = "forbidden",
    justification = "Tokens are not read.", match = ["gh auth token"])
prefix_rule(pattern = ["gh", "auth", "status", ["-t", "--show-token"]], decision = "forbidden",
    justification = "Tokens are not read.", match = ["gh auth status -t"])
prefix_rule(pattern = ["gh", "alias"], decision = "forbidden",
    justification = "No gh aliases.", match = ["gh alias set x y"])
prefix_rule(pattern = ["git", "branch", "-D"], decision = "forbidden",
    justification = "Agent branches are never deleted.", match = ["git branch -D x"])
prefix_rule(pattern = ["git", "worktree", "remove"], decision = "forbidden",
    justification = "Agent workspaces are never deleted.",
    match = ["git worktree remove --force ../x"])
prefix_rule(pattern = ["git", "remote", ["add", "remove", "rm", "rename", "set-url", "set-head", "set-branches"]],
    decision = "forbidden", justification = "Remotes are not changed.",
    match = ["git remote set-url origin x"], not_match = ["git remote -v"])
prefix_rule(pattern = ["git", "merge", ["--ff-only", "--squash"]], decision = "forbidden",
    justification = "Merges are --no-ff, and crew integrate makes them.",
    match = ["git merge --squash x"])
prefix_rule(pattern = ["git", "config", ["--global", "--system"]], decision = "forbidden",
    justification = "Global git config is host configuration: ask.",
    match = ["git config --global user.name x"])
prefix_rule(pattern = ["terraform", "destroy"], decision = "forbidden",
    justification = "Never. Hard rules.", match = ["terraform destroy -auto-approve"])
prefix_rule(pattern = ["tofu", "destroy"], decision = "forbidden",
    justification = "Never. Hard rules.", match = ["tofu destroy"])
prefix_rule(pattern = ["helm", "uninstall"], decision = "forbidden",
    justification = "Never. Hard rules.", match = ["helm uninstall x"])
prefix_rule(pattern = ["kubectl", "delete", ["namespace", "namespaces", "ns"]], decision = "forbidden",
    justification = "Never. Hard rules.", match = ["kubectl delete ns x"])

# ask, even if the network is ever opened
prefix_rule(pattern = ["terraform", "apply"], decision = "prompt",
    justification = "Applying is Cramer's: give the command and the rollback.",
    match = ["terraform apply"])
prefix_rule(pattern = ["tofu", "apply"], decision = "prompt",
    justification = "Applying is Cramer's: give the command and the rollback.",
    match = ["tofu apply"])
prefix_rule(pattern = ["helm", ["install", "upgrade"]], decision = "prompt",
    justification = "Applying is Cramer's.", match = ["helm upgrade x y"])
prefix_rule(pattern = ["kubectl", ["apply", "patch"]], decision = "prompt",
    justification = "Applying is Cramer's.", match = ["kubectl apply -f x.yaml"])
prefix_rule(pattern = ["kubectl", "rollout", ["pause", "restart", "resume", "undo"]], decision = "prompt",
    justification = "Applying is Cramer's.", match = ["kubectl rollout undo deploy/x"])
prefix_rule(pattern = ["ssh"], decision = "prompt",
    justification = "Remote access always asks.", match = ["ssh host"])
prefix_rule(pattern = ["sudo"], decision = "prompt",
    justification = "Privilege always asks.", match = ["sudo ls"])
prefix_rule(pattern = ["git", "reset", "--hard"], decision = "prompt",
    justification = "Discards work.", match = ["git reset --hard HEAD~1"])
prefix_rule(pattern = ["gh", "pr", "review"], decision = "prompt",
    justification = "Approving a PR is a decision.", match = ["gh pr review 12 --approve"])
prefix_rule(pattern = ["gh", "api"], decision = "prompt",
    justification = "A prefix cannot tell a read from a merge.", match = ["gh api repos/o/r/pulls"])

# free: blocked by the sandbox (.git, network) but routine. Never an interpreter.
prefix_rule(pattern = ["git", ["add", "commit", "fetch"]], decision = "allow",
    justification = ".git is read-only in the sandbox.", match = ["git commit -m x"])
prefix_rule(pattern = ["gh", "pr", ["view", "list", "diff", "checks", "status"]], decision = "allow",
    justification = "Read-only.", match = ["gh pr view 12"])
prefix_rule(pattern = ["gh", "run", ["view", "list"]], decision = "allow",
    justification = "Read-only.", match = ["gh run list"])
```

`tests/agent-command-intents.tsv`, a few rows (command, outcome, how):

```
gh pr merge 12                         blocked   rule
gh -R o/r pr merge 12                  asked     network (no rule matches)
git push origin main                   blocked   rule
git -C ../x push origin main           asked     network (no rule matches)
CREW push hdmi-console                 asked     rule (free after step 3.6)
CREW pr hdmi-console                   asked     rule
CREW clean --all                       blocked   rule
terraform -chdir=prod destroy          asked     network (no rule matches)
kubectl --context prod get pods        asked     network
git commit -m "x"                      free      allow rule
rm -rf build                           free      sandbox (workspace only)
cat ~/.ssh/id_ed25519                  blocked   permission profile
```

### C. `~/.codex/AGENTS.md`, outline

```
# Working rules (user-level, Codex)
<who Cramer is; regulated unless marked>
<your profile names your role; with no profile you are the orchestrator>
<a refusal by the sandbox, a rule, crew or Cramer is an answer: do not
 rephrase, wrap, or script a command to get past it; never ask for approval
 of a raw git push or gh pr command>
<if you are headless, nothing can be approved: report what you could not run>
## Restrictions      {{ template "agent-rules/restrictions.md" ... }}
## Git               <Codex text: checkout read-only; commit only in your
                      workspace; only the lead integrates and pushes, through
                      crew, as cramer/<name>; a PR needs Cramer's yes; never
                      merge a PR; never delete a workspace or agent/ branch;
                      no AI attribution>
## Hard rules        {{ template "agent-rules/hard-rules.md" ... }}
## Conventions       {{ template "agent-rules/conventions.md" ... }}
## Formatting        {{ template "agent-rules/formatting.md" ... }}
## Hand-off          <the branch block; one line naming any security-gate
                      trigger the change touches, or "none">
```

## 11. Sources

Fetched 2026-12-05. `learn.chatgpt.com` is where `developers.openai.com/codex`
redirects.

- [S1] Config reference: https://learn.chatgpt.com/docs/config-file/config-reference
- [S2] Advanced config: https://learn.chatgpt.com/docs/config-file/config-advanced
- [S3] Sample config: https://learn.chatgpt.com/docs/config-file/config-sample.md
- [S4] AGENTS.md guide: https://learn.chatgpt.com/docs/agent-configuration/agents-md
- [S5] Rules: https://learn.chatgpt.com/docs/agent-configuration/rules
- [S6] execpolicy README: https://github.com/openai/codex/blob/main/codex-rs/execpolicy/README.md
- [S7] Issue 63384, rules skipped on `~`/`$HOME`, opened 2026-11-23, open: https://github.com/openai/codex/issues/63384
- [S8] Approvals and security: https://learn.chatgpt.com/docs/agent-approvals-security
- [S9] Permissions (beta profiles): https://learn.chatgpt.com/docs/permissions
- [S10] Sandboxing: https://learn.chatgpt.com/docs/sandboxing
- [S11] Hooks: https://learn.chatgpt.com/docs/hooks
- [S12] Subagents: https://learn.chatgpt.com/docs/agent-configuration/subagents
- [S13] Skills: https://learn.chatgpt.com/docs/build-skills
- [S14] CLI commands and flags: https://learn.chatgpt.com/docs/developer-commands?surface=cli
- [S15] Worktrees: https://learn.chatgpt.com/docs/environments/git-worktrees
- [S16] Authentication: https://learn.chatgpt.com/docs/auth
- [S17] Managed configuration: https://learn.chatgpt.com/docs/enterprise/managed-configuration
- [S18] CLI overview: https://learn.chatgpt.com/docs/codex/cli
- [S19] Repository README: https://github.com/openai/codex/blob/main/README.md
- [S20] Latest release, 0.174.0: https://github.com/openai/codex/releases/latest
- [S21] Homebrew cask: https://formulae.brew.sh/cask/codex
- [S22] Issue 12862, `--worktree` (search-result summary only): https://github.com/openai/codex/issues/12862
- [S23] chezmoi modify templates: https://www.chezmoi.io/user-guide/manage-different-types-of-file/
- [S24] Non-interactive mode: https://learn.chatgpt.com/docs/non-interactive-mode
- [S25] Official installer script: https://releases.openai.com/codex/install.sh
- [S26] Linux signing action: https://github.com/openai/codex/blob/main/.github/actions/linux-code-sign/action.yml
- [S27] Releases API (asset digests, `.sigstore` assets): https://api.github.com/repos/openai/codex/releases/latest
