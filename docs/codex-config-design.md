# Codex CLI configuration: design

Date: 2026-12-05 (PT). Status: **design, nothing implemented**. Author: system-designer.
Scope: a Codex CLI setup managed by this repo that is "similar" to `dot_claude/`.
Researched against Codex CLI **0.174.0** (released 2026-12-04) and OpenAI's docs as
fetched on 2026-12-05; sources are numbered `[S1]`..`[S23]` in section 10.
This repo carries no `regulated: false` marker, so it is treated as regulated:
`security-reviewer` reviews this design before anything is built (section 6).

## Conclusions

1. **Recommended shape: one Codex session is one role in one directory. No
   orchestrator-led team inside Codex.** Three ways in:
   - `codex`: a read-only lead. Reads, answers, plans, reviews. It cannot write a
     file in your checkout without stopping to ask you, and that is the sandbox's
     doing, not its good manners.
   - `codex -p solo`: the `solo` agent. Writes in the directory it was started in.
   - `crew codex <role> <task>`: a specialist. `crew` makes the usual
     `<repo>.<role>.<task>` workspace on `agent/<role>/<task>`, starts Codex in it
     with that role's profile, commits leftovers when Codex exits and prints the
     branch block. Your checkout is outside the sandbox's writable roots.

   Codex never pushes and never runs the security gate. Its branches go to the
   Claude orchestrator (or to you) exactly like any other agent branch.
2. **The safety model is inverted, and on the points that matter it is stronger
   than the Claude setup.** Claude allows almost everything and denies a list of
   command spellings. Codex runs commands in an OS sandbox with **no network and a
   read-only `.git`**, so every command that can reach GitHub, a cluster, a cloud
   account or a fleet device stops for approval whatever its spelling. The command
   rules (`forbidden`/`prompt`/`allow`) sit on top as a speed bump, as the deny list
   does today.
3. **Three gaps are real.** (a) Codex's command rules match an argv *prefix* only,
   so 53 of the 81 command entries in the deny list (`git push *--force*`,
   `gh api *--method PUT*`) have no direct equivalent, and an open bug skips every rule when a script
   contains `~` or `$HOME` [S7]. (b) The team: Codex subagents share the parent's
   directory and sandbox, cannot be given their own worktree, tools or a read-only
   sandbox [S12], so the orchestrator's invariants cannot be kept. (c) The
   worktree hooks: there is no `WorktreeCreate`/`WorktreeRemove` event [S11], and
   Codex's own `--worktree` makes detached, randomly named, auto-deleted
   worktrees under `~/.codex/worktrees` [S14][S15].
4. **One source for the rules: shared chezmoi partials.** `Restrictions`, `Hard
   rules`, `Conventions` and `Formatting` move to `.chezmoitemplates/agent-rules/`
   and are included by both `~/.claude/CLAUDE.md` and `~/.codex/AGENTS.md`; role
   texts follow in phase 2. A golden test proves the rendered Claude files stay
   byte-identical. The command deny list is **not** shared: the two formats are
   not translations of each other. Secret paths are shared through a parity test.
5. **Two things I found that differ from the brief.** `codex` is still in
   `.chezmoidata/packages.yaml` as a Homebrew **cask** (line 68): 972c155
   (2026-05-09) removed the formula entry and 2225954 (2026-05-10) added the cask.
   macOS machines therefore already install Codex; Linux has no route. And `docs/`
   is not in `.chezmoiignore`, so `chezmoi apply` deploys this file to
   `~/docs/codex-config-design.md` (the tooling review is already there).
6. **Before any use on Queue work there is a policy question that is yours, not
   mine:** whether Codex, under which OpenAI account and terms, is cleared for
   PHI-adjacent repos (decision D0).

## 1. What Codex supports today

Everything here is from a primary source unless marked. "Not confirmed" items are
collected in section 8.

| Area | Finding | Source |
|---|---|---|
| Docs location | `developers.openai.com/codex/*` now 308-redirects to `learn.chatgpt.com/docs/*` | observed 2026-12-05 |
| Config | `~/.codex/config.toml` (`CODEX_HOME` moves it). Layers, lowest first: user config, profile file, trusted project `.codex/config.toml` (root to cwd), CLI `-c`/flags | [S2] |
| Profiles | One file per profile, `~/.codex/<name>.config.toml`, top-level keys, selected with `--profile/-p`. Since 0.134.0 `[profiles.x]` tables and the `profile` key are no longer read | [S2][S14] |
| Instructions | `~/.codex/AGENTS.md` (or `AGENTS.override.md`), then one file per directory from the project root down to cwd, concatenated, later wins. Capped by `project_doc_max_bytes` (32 KiB). `project_doc_fallback_filenames` names stand-ins where `AGENTS.md` is missing. `developer_instructions` (string) is injected before `AGENTS.md` | [S3][S4] |
| Sandbox | `read-only`, `workspace-write`, `danger-full-access`. In `workspace-write`, `.git` (including a linked worktree's resolved gitdir), `.codex`, `.agents` and `.aws` under a writable root are read-only, and the network is off. macOS: Seatbelt. Linux/WSL2: `bwrap` + seccomp, first `bwrap` on `PATH`, else a bundled helper | [S8][S10] |
| Approvals | `approval_policy`: `on-request`, `never`, or `granular`. `untrusted` is retired, `on-failure` deprecated. `approvals_reviewer`: `user` or `auto_review` (a reviewer model; fails closed) | [S1][S8] |
| Permission profiles (**beta**) | `[permissions.<name>]` with `extends`, `filesystem` entries `read`/`write`/`deny` (paths, `~/`, globs for `deny`), `network`. Selected by `default_permissions`. **Ignored if `sandbox_mode` or `--sandbox` appears in any layer** | [S1][S9] |
| Command rules (**experimental**) | Starlark `prefix_rule(pattern, decision, justification, match, not_match)` in `~/.codex/rules/*.rules`; `allow` / `prompt` / `forbidden`, strictest match wins. `allow` means *run outside the sandbox without asking*. The TUI writes accepted allows to `rules/default.rules`. Test with `codex execpolicy check` (preview) | [S5][S6][S14] |
| Hooks | On by default. `~/.codex/hooks.json` or `[hooks]`. Events include `SessionStart`, `UserPromptSubmit`, `PreToolUse`, `PermissionRequest`, `PostToolUse`, `Stop`, `SubagentStart`, `SubagentStop`, `SessionEnd`. No worktree or cwd event. A hook must be trusted through `/hooks`; a changed hook is **skipped until re-trusted** | [S11] |
| Subagents | On by default. `~/.codex/agents/<name>.toml` with `name`, `description`, `developer_instructions`, optional `model`, `model_reasoning_effort`. `sandbox_mode`, `approval_policy` and `mcp_servers` in an agent file do not override the parent. "Custom agent instructions can ask an agent to avoid edits, but they don't create a separate read-only sandbox." | [S12] |
| Skills | `~/.agents/skills/<name>/SKILL.md` (user), `.agents/skills/` (repo). Invoked with `$name`, `/skills`, or implicitly by description | [S13] |
| Worktrees | `--worktree` is a boolean: "Start in a new managed Git worktree". Managed worktrees live in `$CODEX_HOME/worktrees`, detached HEAD, 15 most recent kept | [S14][S15] |
| TUI | `tui.status_line` and `tui.terminal_title` take lists of built-in item ids (`/statusline`, `/title` write them). `tui.notifications`, `tui.notification_method` is `auto`, `osc9` or `bel` | [S1][S3][S14] |
| MCP | `[mcp_servers.<id>]` (stdio or HTTP, OAuth), `codex mcp add`, `list`, `login` | [S1][S14] |
| Auth | `codex login` (ChatGPT), `--with-api-key`, `--device-auth` (beta). Cached in `~/.codex/auth.json` (plaintext, "treat ... like a password") or the OS keyring per `cli_auth_credentials_store` (`file`, `keyring`, `auto`, `ephemeral`) | [S16] |
| Managed floor | `/etc/codex/requirements.toml` constrains what user config may set (`allowed_approval_policies`, `[rules] prefix_rules`, `[permissions.filesystem] deny_read`, feature pins) | [S17] |
| Install | `curl -fsSL https://chatgpt.com/codex/install.sh \| sh`, `npm i -g @openai/codex`, `brew install --cask codex`, or release tarballs `codex-<triple>.tar.gz` for `x86_64`/`aarch64` `unknown-linux-musl` and both Apple triples | [S18][S19][S21] |

## 2. Mapping: Claude setup to Codex

D = maps directly, C = maps with changes, N = no equivalent.

| Claude piece | Codex | |
|---|---|---|
| `~/.claude/CLAUDE.md` | `~/.codex/AGENTS.md`. Shared sections come from the same partials; the intro and the **Git** section are written for Codex (section 4) | C |
| Repo `AGENTS.md` / `CLAUDE.md` | Read natively. Set `project_doc_fallback_filenames = ["CLAUDE.md"]` so a repo with only `CLAUDE.md` still instructs Codex | D |
| `regulated: false` marker | Codex sees the line as text. Whether it *counts* is a git lookup (your commit, first parent) that stays in the gate. Codex is told: regulated unless you are told otherwise in the conversation, never touch the marker | C, instructions only |
| `defaultMode: auto` | `approval_policy = "on-request"` plus the sandbox. The closest analog of auto mode is `approvals_reviewer = "auto_review"`; I recommend `user` (D3) | C |
| `permissions.allow` (71 `Bash(...)` prefixes, `Edit(**)`, `Read(**)`) | Almost all of it disappears: inside the sandbox nothing in the workspace asks. A handful of `allow` rules cover what the sandbox blocks but is routine (`git add`, `git commit`, `git fetch`, read-only `gh`) | C, inverted |
| `permissions.ask` (16) | `prompt` rules. All of them also stop at the sandbox (network, `.git`, privilege) | D |
| `permissions.deny`, prefix-shaped, 28 entries (`gh pr merge *`, `terraform destroy *`, `kubectl delete namespace *`, `git remote add *`, `git branch -D *`, `gh auth token*`) | `forbidden` rules | D |
| `permissions.deny`, glob-in-the-middle, 53 entries (`git push *--force*`, `git -C * push *`, `gh api *--method PUT*`, `gh * pr merge*`, `curl *pulls/*/merge*`) | **No rule can say this.** Replaced by: `git push` forbidden outright (D2), `gh api` always asks, and everything else falls to the network-off sandbox, which asks | N, backstopped |
| `deny` on `Read(...)`/`Edit(...)` of secrets | `deny` entries in a permission profile. Applies to every sandboxed command, so `cat ~/.ssh/id_ed25519` fails too, which `Read(...)` rules do not promise | C, stronger, beta |
| `deny` on edits to `~/.claude/**` | Sandbox: `~/.codex` and `~/.claude` are outside every writable root; a `.codex` directory inside one is read-only | D, stronger |
| Hook `title.py` (4 events) | `tui.terminal_title = ["spinner", "project", "git-branch"]`. No hook; nothing documents a hook setting the title | C |
| Hook `printf '\a'` on Stop | `tui.notifications`, `tui.notification_method` | D |
| Hooks `WorktreeCreate` / `WorktreeRemove` (`crew hook-create/-remove`) | No such events. `crew codex` creates the workspace *before* starting Codex | N, replaced |
| Hook `SubagentStop` (`crew hook-stop`) | The event exists, but there is no per-subagent worktree to settle and a hook file changed by `chezmoi apply` is skipped until re-trusted. `crew codex` commits leftovers when its child exits | N, replaced |
| `statusLine` script | `tui.status_line` from built-in items only | C |
| `subagentStatusLine` | `/subagents` panel | N |
| `"agent": "orchestrator"` | No documented way to start Codex *as* a named agent [S12]. Roles are profiles; the default session is the read-only lead | N, replaced |
| `"model": "opus"`, `effortLevel` | `model`, `model_reasoning_effort` (D6) | D |
| `agents/*.md`: `model`, `effort` | Profile keys | D |
| `agents/*.md`: `tools`, `disallowedTools` | No per-agent tool list. Read-only roles get the read-only permission profile, which also stops shell writes | C, stronger for reviewers |
| `agents/*.md`: `isolation: worktree` | `crew codex` | N, replaced |
| `agents/*.md`: `memory: user` | Codex memories are global and off by default. Keep them off (`[features] memories = false`): "no PHI in memory" is easier to keep with no memory | N, by choice |
| Orchestrator: routing, delegation | Not carried over (section 5.4) | N |
| Orchestrator: security gate, integrate, push, PR | Not carried over. Codex hands over the branch block and a line naming any gate trigger it touched | N |
| `solo` | `codex -p solo`, minus pushing | C |
| `crew list / path / diff / clean` | Unchanged: Codex workspaces are the same worktrees with the same names | D |
| `/crew` (`commands/crew.md`) | Skill `~/.agents/skills/crew/SKILL.md`, invoked as `$crew` | C |
| `EnterWorktree`, `worktree.baseRef: head` | `crew codex` (cut from your current branch, as today) | C |
| No AI attribution (Git rule 5) | `commit_attribution = ""` plus the written rule | D, key partly confirmed (section 8) |
| Notion MCP permissions | `[mcp_servers.notion]`, phase 3 if wanted | C |
| Self-test, `tests/` | New `tests/codex-config-test.py` and a Codex self-test script | D |

## 3. Safety posture

### 3.1 Recommended default

```
approval_policy     = "on-request"
approvals_reviewer  = "user"            # you answer; see D3 for auto_review
default_permissions = "envious-read"    # plain `codex`: read-only, no network
                    = "envious-write"   # role and solo profiles: workspace only, no network
```

Both permission profiles deny reads of secret paths. No layer ever sets
`sandbox_mode` and nothing ever passes `--sandbox`, because either one silently
switches Codex back to the old settings and drops the deny entries [S9]. The draft
is in appendix A.

Why this is low friction: edits, builds, tests, `grep`, `rm` inside the workspace
never ask. Commits and fetches are allowed by rule. What asks is exactly the set of
things that leave the machine or the workspace.

### 3.2 What enforces each rule

"Sandbox" is OS-enforced. "Rule" is argv-prefix matching: a speed bump. "Approval"
means you see the command and answer. "Written" means instructions only.

| Rule (source) | Codex enforcement | Claude today |
|---|---|---|
| Never merge a PR (Git 2) | Rule `forbidden` on `gh pr merge`; `gh api` asks; other spellings need the network, so approval | deny list (spellings) |
| Never push to `main`, force-push, delete remote refs (Git 2, Hard rules) | Rule `forbidden` on `git push`; other spellings need the network, so approval | deny list (spellings) |
| Your checkout is read-only (Git 1) | **Sandbox** in a `crew codex` session (checkout is not a writable root) and in the plain lead (read-only). `.git` is read-only everywhere, so checkout, switch, reset, stash and clean need approval. `git add`/`git commit` are allowed by rule, so "do not commit in his checkout" is **written** for the lead, which could still commit what you had staged | written |
| Never delete an agent workspace or branch (Git 4) | Sandbox (sibling workspaces and `.git` not writable) + rule `forbidden` on `git worktree remove`, `git branch -D` | deny list (`--force` form), written |
| No AI attribution (Git 5) | `commit_attribution = ""` + written | written |
| `terraform destroy`, `kubectl delete ns`, `helm uninstall` (Hard rules) | Rule `forbidden`; other spellings need the network, so approval | deny list (spellings) |
| Database drops, KMS key deletion, disabling backups or audit logs | Network, so approval. No rule can name them | written |
| Bulk `rm -rf` | Sandbox confines it to the workspace and temp dirs. Inside the workspace: written | allowed (`Bash(rm:*)`), written |
| Prod-context commands need your confirmation | Every remote command needs the network, so **approval**, prod or not. You still have to read the context flag in the prompt | written ("nothing detects the prod context") |
| Nothing applied to prod or fleet by an agent | Approval, as above, plus `prompt` rules on `terraform apply`, `kubectl apply`, `helm upgrade`, `ssh` that keep asking even if the network is ever opened. Refusing is on you | ask list, written |
| No secret reads (`.env`, keys, `~/.ssh`, `~/.aws/credentials`, `~/.kube/config`) | **Sandbox** `deny` in the permission profile (beta); environment variables named `*KEY*`/`*SECRET*`/`*TOKEN*` are stripped from commands | `Read(...)` deny, written for shell |
| No secrets or PHI in code, commits, logs | Written | written |
| No host modification (Restrictions) | Sandbox: nothing outside the workspace is writable; `sudo` asks | ask on `sudo`, written |
| Do not edit the agent rules themselves | Sandbox | deny list |
| Do not work around the controls | Written | written |

### 3.3 Limits you should know before trusting it

- **Rules are skipped by scripts they cannot parse.** A `bash -lc` script with a
  redirection, substitution, variable or glob is evaluated as one opaque command
  that no rule matches [S5]; an open bug extends this to any script containing `~`
  or `$HOME` [S7]. A `forbidden` rule is therefore never the last line. The
  sandbox is: the skipped command still has no network and no writable `.git`.
- **`allow` runs the command outside the sandbox.** The allow list must never
  contain an interpreter or build tool (`python`, `bash`, `make`, `npm`, `env`,
  `xargs`). Even `git commit` is an unsandboxed path through commit hooks
  (`pre-commit` is in `packages.yaml`): accepted, because Claude has no sandbox
  at all, and because the alternative is a prompt on every commit.
- **Approval fatigue is the failure mode.** Accepting "always allow" in the TUI
  appends an `allow` to `~/.codex/rules/default.rules`, which chezmoi does not
  manage. A `forbidden` in the managed file still wins (strictest match), and the
  self-test lists what has accumulated there.
- **A trusted project can change the posture.** A trusted repo's
  `.codex/config.toml`, rules and hooks load above the profile [S2]. Leave
  projects untrusted unless you have read their `.codex/`; `AGENTS.md` is read
  either way.
- **If it breaks:** a profile Codex cannot enforce is refused, not ignored [S9].
  What Codex does when the Linux sandbox cannot start is not documented beyond "a
  startup warning" [S10]; the self-test must fail loudly on that (step 1.4).

### 3.4 Options weighed for the sandbox

| Option | For | Against |
|---|---|---|
| **A. Permission profiles with `deny` (recommended)** | The only mechanical answer to "no secret reads"; read-only and read-write variants share one deny list | Beta; one stray `sandbox_mode` disables it silently; macOS glob enforcement is not spelled out [S9] |
| B. Legacy `sandbox_mode = "workspace-write"` | Stable, the documented default | Reads are unrestricted: secret reads become written-only |
| C. B plus `/etc/codex/requirements.toml` `deny_read` | Mechanical, and user config cannot relax it | Needs `sudo` and a file outside `$HOME`; documented for admins, not confirmed for a personal machine (D8) |

Fallback if A fails its probe at the pinned version: B, with the loss stated in
`AGENTS.md`.

Rejected: a `PreToolUse` guard hook to regex what prefix rules cannot. It is the
mechanism you retired from the Claude side on 2026-10-20 (3dcda2f), Codex skips a
hook whose file changed until it is re-trusted [S11], and the docs call tool hooks
"a useful guardrail, not a complete enforcement boundary".

## 4. Single source of truth

| Option | For | Against |
|---|---|---|
| **A. Shared partials, both files rendered (recommended)** | The layout says what is shared; the repo already works this way (`python-shebang`); a wording change lands in both tools at once | `CLAUDE.md` becomes `CLAUDE.md.tmpl`; you edit a partial, not the file you read |
| D. Keep `CLAUDE.md` as is; the Codex template slices sections out of it by heading | Claude side untouched | String-slicing prose; two sentences inside the shared sections name Claude files and need exact-match replacement, which breaks on every rewording |
| B. One file for both (symlink, or `@import`) | No machinery | The text names `settings.json`, `EnterWorktree` and the orchestrator; Codex would be told about tools it does not have. `AGENTS.md` has no documented import |
| C. A generator script and a structured source | Could also emit both deny formats | A second templating system next to chezmoi's |
| E. Maintain twice, test for drift | Simplest today | It is the thing you asked to avoid |

**Recommendation: A, for prose.** Concretely:

- `.chezmoitemplates/agent-rules/{restrictions,hard-rules,conventions,formatting}.md`
  hold the section bodies. Each is called with a harness name,
  `{{ template "agent-rules/hard-rules.md" (dict "harness" "claude") }}`, and only
  two sentences branch on it: the one in **Hard rules** that names the enforcer
  (`permissions.deny` in `settings.json` / the sandbox and `envious.rules`) and the
  one in **Conventions** that says where the marker lookup lives.
- `dot_claude/CLAUDE.md.tmpl` = today's intro + today's **Git** section + the four
  partials. **Done means byte-identical output** to `dot_claude/CLAUDE.md` at the
  commit before the change.
- `private_dot_codex/AGENTS.md.tmpl` = a Codex intro + a Codex **Git** section +
  the same four partials + the hand-off block.
- Phase 2 does the same for roles: `.chezmoitemplates/agent-roles/<role>.md` feeds
  `dot_claude/agents/<role>.md.tmpl` (frontmatter + body, byte-identical) and the
  `developer_instructions` of `~/.codex/<role>.config.toml`.

**The deny list is not shared, on purpose.** Claude's is globs over a command
string; Codex's is argv prefixes over a default that already blocks the network.
A shared source would be the common subset plus per-tool annotations: more text
than the two lists. Instead:

- one table of sample commands with the outcome each tool must give
  (`blocked` / `asked` / `free`) lives in `tests/` and drives the Codex checks
  (appendix B); you read the Claude column against `settings.json` by eye;
- secret **paths** do translate: a test asserts every `Read(...)` deny in
  `dot_claude/settings.json` has a matching `deny` in the Codex profile.

**Repo `AGENTS.md`.** Codex appends it after the global file, so repo guidance
wins on conflict, as with Claude. This repo's `AGENTS.md` already declares itself
the single source for agent instructions; it gains a `private_dot_codex/` entry in
its layout list (step 1.3). The 32 KiB cap covers the concatenation: the global
file renders to about 8 KiB and role text travels in `developer_instructions`, so
there is room.

## 5. Layout, packaging, crew

### 5.1 Files

| Source | Deployed | Phase |
|---|---|---|
| `.chezmoitemplates/agent-rules/*.md` | (partials) | 1 |
| `dot_claude/CLAUDE.md.tmpl` (renamed from `CLAUDE.md`) | `~/.claude/CLAUDE.md`, unchanged | 1 |
| `private_dot_codex/AGENTS.md.tmpl` | `~/.codex/AGENTS.md` | 1 |
| `.chezmoitemplates/codex/config.toml` | (partial: the managed keys, as commented TOML) | 1 |
| `private_dot_codex/modify_private_config.toml` | `~/.codex/config.toml` | 1 |
| `private_dot_codex/solo.config.toml.tmpl` | `~/.codex/solo.config.toml` | 1 |
| `private_dot_codex/rules/envious.rules` | `~/.codex/rules/envious.rules` | 1 |
| `.chezmoidata/agent-secrets.yaml` | (data: secret paths and globs for both permission profiles) | 1 |
| `.chezmoiscripts/run_onchange_after_install-codex.sh.tmpl` | Linux: `~/.local/bin/codex` | 1 |
| `.chezmoiscripts/run_onchange_after_codex-selftest.sh.tmpl` | (runs) | 1 |
| `tests/codex-config-test.py`, `tests/agent-rules-test.py`, `tests/agent-command-intents.tsv` | (repo only) | 1 |
| `.chezmoitemplates/agent-roles/<role>.md`, `dot_claude/agents/<role>.md.tmpl` | `~/.claude/agents/<role>.md`, unchanged | 2 |
| `private_dot_codex/<role>.config.toml.tmpl` (7 roles) | `~/.codex/<role>.config.toml` | 2 |
| `dot_claude/bin/executable_crew` (+ `crew codex`) | `~/.claude/bin/crew` | 2 |
| `dot_agents/skills/crew/SKILL.md` | `~/.agents/skills/crew/SKILL.md` | 3 |

Notes for the builder:

- **`private_dot_codex`**: `~/.codex` holds `auth.json`, so the directory is 0700.
  `auth.json`, `history.jsonl`, `sessions/`, `worktrees/` and
  `rules/default.rules` are never in the source.
- **`config.toml` is written by Codex too** (project trust entries, `/statusline`
  and `/title` choices, `codex features enable` [S1][S14]). A plain managed file
  would make `chezmoi apply` stop and ask on every run. So the target is a chezmoi
  *modify template* [S23]: render the managed partial, parse it, copy the
  `[projects]` table from the existing file, write the result. Managed keys always
  win; anything else Codex wrote is dropped, which is the safe direction. Checked
  on chezmoi 2.74.1: `fromToml`, `toToml`, `set`/`get` round-trip a nested
  `[projects."<path>"]` table and an empty input. The deployed file loses its
  comments; the partial keeps them. Fallback if this proves fragile: a plain
  managed file and the overwrite prompt.
- **Rules file name.** `envious.rules`, never `default.rules`: Codex owns that one.
- **Rollback for the whole thing:** revert the merge, then add `.codex/AGENTS.md`,
  `.codex/config.toml`, `.codex/*.config.toml`, `.codex/rules/envious.rules` and
  `.agents/skills/crew` to `.chezmoiremove`. Nothing else on the host changes
  except the Linux binary (`rm ~/.local/bin/codex`).

### 5.2 Packaging

- **macOS:** nothing to add; the `codex` cask is already listed. It floats with
  `brew bundle`.
- **Linux:** there is no apt package. Recommended: a pinned release, in the style
  of the Nerd Font script. `packages.codex` in `packages.yaml` holds `version` and
  one `sha256` per architecture; `install-codex` downloads
  `codex-<triple>.tar.gz` from the `rust-v<version>` GitHub release, verifies it,
  and installs the single binary as `~/.local/bin/codex`. The archive holds one
  executable named after the platform [S19]. Add `bubblewrap` to the apt list:
  Codex uses the first `bwrap` on `PATH` and the docs ask for the distribution
  package [S10]. This machine (Ubuntu 26.04.1) already has `/usr/bin/bwrap`.
- **Ubuntu 24.04**, the floor from tooling-review decision 12, needs an AppArmor
  profile loaded with `sudo` before `bwrap` may create a user namespace [S10].
  That is a host change for you to make; the self-test detects it and prints the
  documented commands rather than running them.
- Set `check_for_update_on_startup = false`; the version is the repo's to move.
  The self-test asserts a version floor on both OSes, because the semantics this
  design leans on changed inside the last 40 releases (profiles at 0.134.0, the
  rule-skipping regression reported from 0.163.0 [S2][S7]).
- Alternatives: the official `curl | sh` installer (what the script already does
  for Claude Code; unpinned, self-updating), or Homebrew on Linux (the cask
  supports it [S21]; you do not run brew there). D7.

### 5.3 `crew` under Codex

`crew` stays where it is and gains one subcommand. Contract:

```
crew codex <role> [task words...] [-- <codex args>]
```

| Role | Workspace | Profile sandbox | On exit |
|---|---|---|---|
| `system-designer`, `craft-engineer`, `infra-engineer`, `hardware-engineer` | new `<repo>.<role>.<task>` on `agent/<role>/<task>`, cut from the main checkout's HEAD, `branch.<b>.agent-base` recorded, `.worktreeinclude` copied: the same steps `hook-create` takes | `envious-write`, rooted at the workspace | `commit_leftovers` as `[<role>] <task>`, then the branch block on stdout |
| `spike-engineer` | none: your checkout | `envious-write` | `stop_in_checkout`, as `hook-stop` does today |
| `security-reviewer`, `incident-responder` | none: your checkout | `envious-read` | nothing |

- It runs `codex --profile <role> --cd <path> <codex args>` as a child and waits.
  It refuses `--sandbox`, `--yolo`, `--dangerously-bypass-approvals-and-sandbox`,
  `--approve-for-me` and `--worktree` in `<codex args>`, and refuses to start
  without a terminal (a role is started by you, as `solo` requires).
- Workspace creation is taken out of `create_workspace` into one function both
  callers use; naming, `free_task`, the lock and base tracking are not duplicated.
- `crew list / path / diff / clean` need no change. `crew clean` stays yours.
- `solo` is not a `crew` role: `codex -p solo` in the directory of your choice.

Rejected: Codex's `--worktree`. No name, no branch, a location under
`~/.codex/worktrees`, and automatic deletion beyond the 15 most recent [S14][S15],
against "never delete an agent workspace".

### 5.4 The team: options

| Option | What it is | Verdict |
|---|---|---|
| **T1. Role sessions (recommended)** | Section 5.3. You pick the role; the Claude orchestrator or you gate, integrate and push | Keeps every invariant that has a mechanism; costs the in-session delegation |
| T2. Codex subagents | `~/.codex/agents/<role>.toml` from the same role partials, a lead told to delegate | Specialists would write in the lead's directory under the lead's sandbox: no workspace per run, no read-only reviewer, and the lead must be writable in your checkout for any of them to write. Breaks Git rule 1 at the mechanism |
| T3. A Codex lead that shells out to `crew codex --exec` | Headless `codex exec` children, each in its own workspace and sandbox; a reviewer child returning a schema-checked verdict (`--output-schema`) | Feasible on paper and the only native route to a real gate; needs a spike (non-interactive children cannot be approved [S12], so they cannot fetch dependencies). Phase 3, only if you want a Codex-native team |

With T1 the orchestrator needs one sentence: a branch made by `crew codex` is an
agent branch like any other. That is an edit to `dot_claude/agents/orchestrator.md`
(step 2.4) and goes through the gate.

### 5.5 What is cheap to change later, and what is not

- **Cheap:** every rule, the secret-path list, the reviewer (D3), models and
  effort, the default sandbox of plain `codex` (D4). Each is one line in one file.
- **Expensive:** the partial layout once the Claude files render from it (every
  later wording change goes through it); the profile names, which are the role
  names `crew codex` accepts; and the `<repo>.<role>.<task>` /
  `agent/<role>/<task>` naming, which is the contract between the two tools and
  with the orchestrator. Section 5.3 changes none of the existing names.
- **A template error fails closed.** A missing partial or a TOML error in the
  managed config stops `chezmoi apply` at that file; the previous
  `~/.codex/config.toml` stays in place.

## 6. Build plan for craft-engineer

**Before step 1:** your answers to D0-D5 and D7; `security-reviewer` reviews this
document (it defines agent permissions, secret-path handling and credential
storage). Steps inside a phase are separate commits; 1.1 is its own branch so it
can be reverted alone. Nothing here needs `infra-engineer`: no cloud
resource, no service, one user-level binary on Linux.

### Phase 1: one safe agent

| Step | Work | Done when |
|---|---|---|
| 1.1 | Shared rule partials; `CLAUDE.md` to `CLAUDE.md.tmpl`; self-test hash line follows the new paths | `tests/agent-rules-test.py`: `chezmoi execute-template --source <repo>` output of `CLAUDE.md.tmpl` equals `git show <base>:dot_claude/CLAUDE.md` byte for byte; skipped with a visible notice when chezmoi is absent, as `title-test.py` does for its render check |
| 1.2 | Packaging: `bubblewrap`, `packages.codex`, `install-codex` | A test in the style of `nerd-font-test.py`: wrong sha256 refuses, right one installs into a temp `HOME`, re-run is a no-op, macOS renders empty |
| 1.3 | `AGENTS.md.tmpl`, managed config partial, modify template, `solo` profile, `envious.rules`, `agent-secrets.yaml`; repo `AGENTS.md` layout entry | `tests/codex-config-test.py` (below) |
| 1.4 | Codex self-test script; `make test` runs the new tests | below |
| 1.5 | Probes V1-V12 (section 8) on a logged-in machine, results appended to this document | each probe has an observed answer; any "no" on V1, V3, V4 or V6 stops the rollout and comes back to design |

`tests/codex-config-test.py`, on the source tree, no Codex needed:

- the managed partial and every profile parse with `tomllib`; `approval_policy` is
  `on-request`; `default_permissions` names a defined profile; **no layer contains
  `sandbox_mode` or `[sandbox_workspace_write]`**; no profile enables the network;
  nothing names `danger-full-access`; `memories`, `hooks`, analytics and feedback
  are off; `commit_attribution` is empty;
- the modify template, given an empty file, a file with `[projects]`, and a file
  with a hostile `default_permissions = ":danger-full-access"`, returns the
  managed keys in all three and keeps only `[projects]`;
- every `Read(...)` deny in `dot_claude/settings.json` has a `deny` in both
  permission profiles;
- every `prefix_rule` has a `justification`, and every `forbidden` or `prompt`
  rule has a `match` example; no `allow` pattern starts with an interpreter or a
  build tool;
- the rendered `AGENTS.md` contains the four shared sections, mentions no
  `~/.claude/settings.json`, `EnterWorktree` or `orchestrator.md`, is under
  16 KiB, and holds nothing that looks like a key or token.

Self-test after `chezmoi apply` (`OKAY`/`FAIL` lines like the Claude one; one
`SKIP` line and exit 0 when `codex` is not installed):

- `codex --version` is at or above the floor; `bwrap` is on `PATH` on Linux;
- `codex execpolicy check --rules ~/.codex/rules/envious.rules -- <cmd>` gives the
  expected decision for every row of `tests/agent-command-intents.tsv`;
- sandbox probes with `codex sandbox` under each permission profile, in a temp
  directory with decoy files: a write outside the workspace fails, a read of a
  denied decoy fails, an outbound connection fails, a write inside succeeds. The
  exact `codex sandbox` syntax is not documented in what I read (V4);
- `~/.codex` is 0700; the profiles exist; `rules/default.rules`, if present, has
  its `allow` lines printed as a notice.

It re-runs on content change only, so a `brew upgrade` on macOS does not trigger
it: add `make codex-selftest` to run it on demand.

### Phase 2: roles and workspaces

| Step | Work | Done when |
|---|---|---|
| 2.1 | Role partials; `dot_claude/agents/<role>.md.tmpl` for the seven specialists and `solo` (`orchestrator.md` has no Codex counterpart and stays a plain file) | golden test: all eight rendered files byte-identical to today's |
| 2.2 | Seven role profiles (`developer_instructions` from the partial via `toJson`) | each parses; its instructions equal the rendered partial; read-only roles use `envious-read` |
| 2.3 | `crew codex` | scratch-repo tests with a stub `codex` on `PATH`: names, base, branch block, leftovers committed, refused flags, no-TTY refusal, in-checkout and read-only roles; the existing crew self-test still passes |
| 2.4 | One sentence in `orchestrator.md` | security gate |

### Phase 3: niceties, each optional

`$crew` skill; `tui.status_line` (set once with `/statusline`, copy the ids into
the partial); fish completions (`codex completion fish`); Notion MCP; a network
proxy allow-list for package registries so installs stop asking
(`features.network_proxy` + `network.domains` [S9]); a trial of `auto_review`;
`/etc/codex/requirements.toml` (D8); T3.

**First task for craft-engineer:** step 1.1. It changes nothing a user can see,
proves the partial mechanism, and everything else builds on it.

## 7. Open decisions for Cramer

| # | Decision | Recommendation | If you choose otherwise |
|---|---|---|---|
| D0 | Is Codex cleared for Queue's regulated repos, and under which sign-in (ChatGPT workspace or API key)? Retention and data-sharing follow the account [S16] | Settle it before first use outside a `regulated: false` repo. This is a compliance decision, not a config one | Nothing in this design can enforce it; `AGENTS.md` can only carry the answer as a written rule |
| D1 | What Codex is for: role sessions + solo (T1), solo only, or a native team | T1 | Solo only: drop phase 2, keep everything else. Native team: T3 needs a spike first; T2 I advise against |
| D2 | May Codex push? | Never: `git push` is `forbidden`, branches are handed over | "Ask each time": the rule becomes `prompt`, plus `forbidden` on the prefixes that can be named (`--force`, `-f`, `--mirror`, `--delete`, `origin main`). `git push -u origin main` and `git push origin +x` are then held back only by you reading the prompt. No rule can express "only `cramer/*`" |
| D3 | Who answers approval prompts | `user`. With the network off, this is what makes "prod needs my confirmation" mechanical | `auto_review`: far fewer prompts, but a model applies your rules (via `auto_review.policy`) to prod commands instead of you. Whether `prompt` rules still reach you under it is not documented (V2) |
| D4 | What plain `codex` may do in your checkout | Read-only lead. Mirrors "none is made in my checkout" | Workspace-write: Codex's own default. Zed's `codex-acp` agent uses the base config and I found no way to hand it a profile, so with my recommendation it asks before every edit |
| D5 | May `CLAUDE.md` and the agent files become templates fed by shared partials? | Yes, with the byte-identity tests | Option D (slice `CLAUDE.md`), or two copies and a drift test. Either works for phase 1; both get worse in phase 2 |
| D6 | Models and effort per role | Leave `model` unset (the account default) and set only `model_reasoning_effort`: `high` for system-designer and security-reviewer, `low` for spike-engineer, `medium` elsewhere | Name them and they go in the profiles. The docs' examples use `gpt-6.1-sol` and `gpt-6.2-sol`; I did not verify what your plan offers (`codex debug models` lists it) |
| D7 | Linux install route | Pinned release with sha256 | `curl \| sh`: one line, matches Claude Code, but the binary moves under a config whose semantics are version-sensitive |
| D8 | A root-owned floor in `/etc/codex/requirements.toml` | Defer to phase 3, then decide on the probe results | It is the only layer an agent-editable file cannot relax, and it needs `sudo` on every machine |

Also yours, not Codex-specific: whether `docs/` is meant to be deployed to
`~/docs`. If not, `docs` goes in `.chezmoiignore` and `docs/` in `.chezmoiremove`.

## 8. Risks, and what I could not verify

**Risks**

1. **Experimental and beta foundations.** Rules are "experimental and may
   change" [S5]; permission profiles are beta [S9]; `execpolicy check` is preview
   [S14]. The pin, the version floor and the self-test are the mitigation.
2. **Rule bypass by unparseable scripts** [S5][S7], open as of 2026-12-05. The
   design does not rest on rules; the instructions say not to exploit it.
3. **Release cadence.** The docs' own screenshots show 0.143.0 while the current
   release is 0.174.0 [S18][S20]. Expect breakage on upgrade; upgrade on purpose.
4. **Unsandboxed `allow` rules and accumulated "always allow" answers** (3.3).
5. **Transcripts on disk.** `~/.codex/history.jsonl` and session files hold what
   the agent read, like `~/.claude/projects`. Same handling; `history.persistence
   = "none"` exists if you want less.
6. **Two tools, one stash stack and one set of worktrees.** A Claude and a Codex
   session in the same repo are no different from two Claude sessions; `crew`'s
   lock covers workspace creation.
7. **Templating the Claude files** could alter text you tuned. The golden tests
   are the guard; step 1.1 is isolated so it reverts alone.

**Not confirmed from a primary source** (V = probe in step 1.5)

| # | Question | Why it matters |
|---|---|---|
| V1 | Does a `forbidden` rule stop a command that would otherwise run *inside* the sandbox (`gh auth token` needs no network)? The docs describe rules as governing commands "outside the sandbox"; issue [S7] shows a forbidden `cat` rejected | If not, in-sandbox `forbidden` rows are written-only |
| V2 | Does a `prompt` rule reach the user under `on-request`, and under `auto_review`? | D3 |
| V3 | An unparseable script with a forbidden command inside: does it stop at the sandbox as section 3 assumes? | The backstop |
| V4 | Permission-profile `deny`: enforced for shell reads and for `apply_patch`, on Linux and macOS? Exact `codex sandbox` syntax for testing a named profile | Secret reads |
| V5 | In a linked worktree, does `git commit` fail in the sandbox and succeed through the `allow` rule? | Commit checkpoints |
| V6 | What Codex does when the Linux sandbox cannot start: refuse, or run unsandboxed? | Fail-open risk |
| V7 | Does a new workspace path trigger a project-trust prompt, and what exactly does Codex write to `config.toml`? | The modify template's keep-list |
| V8 | Do `default_permissions` and `developer_instructions` in a profile file overlay the base as documented; is there a size limit on `developer_instructions`? | Roles |
| V9 | Is the Docker socket reachable from the sandbox? | It would be a sandbox escape |
| V10 | Is a keyring available on your Linux and WSL machines (`cli_auth_credentials_store`)? | `auth.json` in plaintext otherwise |
| V11 | `commit_attribution`: I saw it only in a search-result summary of the config reference, not in the pages I read in full | Git rule 5 |
| V12 | What a syntax error in a `.rules` file does at startup | Fail-open risk |

Also unconfirmed: whether custom prompts (`~/.codex/prompts/*.md`) still exist (no
page I read mentions them; the design uses a skill); the full list of
`tui.status_line` ids; whether `/etc/codex/requirements.toml` is honoured outside
an enterprise deployment; `--worktree`'s rollout version (secondary source only);
whether Zed's `codex-acp` reads `~/.codex/config.toml` (assumed).

## 9. Appendices: drafts

**Drafts. Not validated against a running Codex. No secrets, no real hosts.**

### A. Managed config (`.chezmoitemplates/codex/config.toml`)

```toml
# DRAFT. Never add sandbox_mode or [sandbox_workspace_write]: either one switches
# Codex back to the legacy sandbox and drops every deny below.
approval_policy     = "on-request"
approvals_reviewer  = "user"
default_permissions = "envious-read"
model_reasoning_effort = "medium"
project_doc_fallback_filenames = ["CLAUDE.md"]
commit_attribution  = ""
web_search          = "cached"
cli_auth_credentials_store = "auto"
check_for_update_on_startup = false

[features]
memories = false
hooks    = false          # none are defined; a trusted repo's hooks stay off too

[analytics]
enabled = false

[feedback]
enabled = false

[shell_environment_policy]
inherit = "all"
ignore_default_excludes = false     # drop *KEY*, *SECRET*, *TOKEN* from commands

[tui]
notifications       = ["agent-turn-complete", "approval-requested"]
notification_method = "auto"
terminal_title      = ["spinner", "project", "git-branch"]

[permissions.envious-read]
description = "Read the workspace, write nothing, no network, no secrets."
extends = ":read-only"

[permissions.envious-read.network]
enabled = false

[permissions.envious-read.filesystem]
# rendered from .chezmoidata/agent-secrets.yaml (same list in both profiles)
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

[permissions.envious-write]
description = "Write inside the workspace only, no network, no secrets."
extends = ":workspace"
# ...same network table and the same two filesystem tables, plus:
# [permissions.envious-write.filesystem]
# "~/.claude" = "read"      # stays read-only even if $HOME is the workspace
```

Profile, `~/.codex/solo.config.toml`:

```toml
# DRAFT
default_permissions = "envious-write"
developer_instructions = """<the solo role text, Codex variant>"""
```

### B. Rules (`private_dot_codex/rules/envious.rules`) and the intents table

```python
# DRAFT. A speed bump, not a boundary: the sandbox is the boundary.

# never
prefix_rule(pattern = ["gh", "pr", "merge"], decision = "forbidden",
    justification = "Landing a PR is Cramer's alone. Say it is ready and stop.",
    match = ["gh pr merge 12 --squash"], not_match = ["gh pr view 12"])
prefix_rule(pattern = ["git", "push"], decision = "forbidden",
    justification = "Codex does not push. End with the branch block.",
    match = ["git push", "git push origin main", "git push --force"])
prefix_rule(pattern = ["gh", "auth", "token"], decision = "forbidden",
    justification = "Tokens are not read.", match = ["gh auth token"])
prefix_rule(pattern = ["gh", "auth", "status", ["-t", "--show-token"]], decision = "forbidden",
    justification = "Tokens are not read.", match = ["gh auth status -t"])
prefix_rule(pattern = ["gh", "alias"], decision = "forbidden",
    justification = "No gh aliases.", match = ["gh alias set x y"])
prefix_rule(pattern = ["git", "branch", "-D"], decision = "forbidden",
    justification = "Agent branches are never deleted.", match = ["git branch -D x"])
prefix_rule(pattern = ["git", "worktree", "remove"], decision = "forbidden",
    justification = "Agent workspaces are never deleted; crew clean is Cramer's.",
    match = ["git worktree remove --force ../x"])
prefix_rule(pattern = ["git", "remote", ["add", "remove", "rm", "rename", "set-url", "set-head", "set-branches"]],
    decision = "forbidden", justification = "Remotes are not changed.",
    match = ["git remote set-url origin x"], not_match = ["git remote -v"])
prefix_rule(pattern = ["git", "merge", ["--ff-only", "--squash"]], decision = "forbidden",
    justification = "Merges are --no-ff, and not yours to make.", match = ["git merge --squash x"])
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

`tests/agent-command-intents.tsv`, a few rows (command, Codex outcome, how):

```
gh pr merge 12                         blocked   rule
gh -R o/r pr merge 12                  asked     network (no rule matches)
git push origin main                   blocked   rule
git -C ../x push origin main           asked     network (no rule matches)
terraform -chdir=prod destroy          asked     network (no rule matches)
kubectl --context prod get pods        asked     network
git commit -m "x"                      free      allow rule
rm -rf build                           free      sandbox (workspace only)
cat ~/.ssh/id_ed25519                  blocked   permission profile
```

Only the `rule` rows are checkable with `codex execpolicy check`; the others are
the sandbox probes of step 1.4.

### C. `~/.codex/AGENTS.md`, outline

```
# Working rules (user-level, Codex)
<who Cramer is; regulated unless he says otherwise in the conversation>
<you are one agent in one directory; your profile names your role; no profile
 means you are the lead: read, answer, plan, review, and change nothing>
<a refusal by the sandbox, a rule or Cramer is an answer: do not rephrase,
 wrap, or script a command to get past it>
## Restrictions      {{ template "agent-rules/restrictions.md" ... }}
## Git               <Codex text: checkout read-only; commit in your workspace
                      only; never push, merge, rebase, or delete a workspace or
                      agent/ branch; never merge a PR; no AI attribution>
## Hard rules        {{ template "agent-rules/hard-rules.md" ... }}
## Conventions       {{ template "agent-rules/conventions.md" ... }}
## Formatting        {{ template "agent-rules/formatting.md" ... }}
## Hand-off          <the branch block; one line naming any security-gate
                      trigger the change touches, or "none">
```

## 10. Sources

All fetched 2026-12-05. `learn.chatgpt.com` is where `developers.openai.com/codex`
redirects.

- [S1] Config reference: https://learn.chatgpt.com/docs/config-file/config-reference
- [S2] Advanced config (profiles, layering, trust): https://learn.chatgpt.com/docs/config-file/config-advanced
- [S3] Sample config: https://learn.chatgpt.com/docs/config-file/config-sample.md
- [S4] AGENTS.md guide: https://learn.chatgpt.com/docs/agent-configuration/agents-md
- [S5] Rules: https://learn.chatgpt.com/docs/agent-configuration/rules
- [S6] execpolicy README: https://github.com/openai/codex/blob/main/codex-rs/execpolicy/README.md
- [S7] Issue 63384, rules skipped on `~`/`$HOME`, opened 2026-11-23, open: https://github.com/openai/codex/issues/63384
- [S8] Approvals and security: https://learn.chatgpt.com/docs/agent-approvals-security
- [S9] Permissions (beta profiles): https://learn.chatgpt.com/docs/permissions
- [S10] Sandboxing (Linux prerequisites): https://learn.chatgpt.com/docs/sandboxing
- [S11] Hooks: https://learn.chatgpt.com/docs/hooks
- [S12] Subagents: https://learn.chatgpt.com/docs/agent-configuration/subagents
- [S13] Skills: https://learn.chatgpt.com/docs/build-skills
- [S14] CLI commands and flags: https://learn.chatgpt.com/docs/developer-commands?surface=cli
- [S15] Worktrees (desktop app page): https://learn.chatgpt.com/docs/environments/git-worktrees
- [S16] Authentication: https://learn.chatgpt.com/docs/auth
- [S17] Managed configuration: https://learn.chatgpt.com/docs/enterprise/managed-configuration
- [S18] CLI overview: https://learn.chatgpt.com/docs/codex/cli
- [S19] Repository README: https://github.com/openai/codex/blob/main/README.md
- [S20] Latest release, 0.174.0: https://github.com/openai/codex/releases/latest
- [S21] Homebrew cask: https://formulae.brew.sh/cask/codex
- [S22] Issue 12862, `--worktree` (search-result summary only): https://github.com/openai/codex/issues/12862
- [S23] chezmoi modify templates: https://www.chezmoi.io/user-guide/manage-different-types-of-file/
