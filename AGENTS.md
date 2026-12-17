# AGENTS.md

This file provides guidance to AI coding agents working with code in this repository. It is the single source of truth for agent instructions; tool-specific files (e.g. `CLAUDE.md`) should only reference it.

## What this repo is

A personal dotfiles and environment provisioning repo managed by [chezmoi](https://www.chezmoi.io/). It targets both macOS (Homebrew) and Linux (apt/Ubuntu/Debian), and provisions shell config, tooling, scripts, and application configs.

Bootstrap from scratch:
```bash
sh -c "$(curl -fsLS get.chezmoi.io/lb)" -- init --apply mjcramer/envious
```

## Key commands

```bash
# Apply dotfiles from a local checkout
chezmoi init --source . --apply

# Re-apply after changes
chezmoi apply -v

# Preview what would change
chezmoi diff

# Sync from remote and re-apply
chezmoi update && chezmoi apply

# Run Homebrew bundle (macOS)
make brew

# Reset chezmoi script state (force re-run of run_once/run_onchange scripts)
make chez-delete-state
```

## Chezmoi conventions

File naming drives chezmoi behavior:

| Prefix/suffix | Meaning |
|---|---|
| `dot_` | Becomes `.` in the home directory |
| `private_` | Written with restricted permissions (600/700) |
| `readonly_` | Written read-only |
| `executable_` | Written with execute bit |
| `.tmpl` suffix | Processed as a Go template before writing |
| `run_once_` | Script runs once (tracked by content hash) |
| `run_onchange_` | Script re-runs whenever its content changes |
| `run_after_` | Script runs after all other scripts |

Templates have access to chezmoi data variables (e.g., `.chezmoi.os`, `.email`, `.username`) and the data defined in `.chezmoidata/packages.yaml` (accessed as `.packages.*`).

## Repository layout

- `.chezmoitemplates/python-shebang` — the per-OS/arch `python3 -ISB` interpreter line; every Python entry point under `dot_claude/` starts with `#!{{ template "python-shebang" . }}` (see `docs/claude-tooling-review.md` §3.3)
- `.chezmoitemplates/agent-rules/` — the working rules shared between agent harnesses, one partial per section body (`restrictions.md`, `hard-rules.md`, `conventions.md`, `formatting.md`). `dot_claude/CLAUDE.md.tmpl` holds Claude's own intro, its **Git** section and the headings, and places the partials with `{{ template "agent-rules/<name>.md" $rules }}`, where `$rules` is `dict "harness" "claude"`: a partial sees the harness name and nothing else, so it cannot vary by machine. A sentence that only fits one harness sits in `{{ if eq .harness "claude" }}…{{ else }}{{ fail … }}{{ end }}`, so a harness without wording of its own is a render error. `tests/agent-rules-test.py` holds the rendered `~/.claude/CLAUDE.md` to `tests/golden/claude/CLAUDE.md.golden` byte for byte, on this machine and with other OS/arch values overridden, and lists the only template actions these files may use; change a rule by editing the partial and regenerating the golden in the same commit (the command is in the test's header)
- `.chezmoidata/packages.yaml` — package lists for Homebrew (brews, casks, VS Code extensions) and apt, consumed by the install script template; also the pinned Nerd Font release for Linux (`packages.nerd_font`: version, archive, sha256)
- `.chezmoidata/agent-secrets.yaml` — the paths no coding agent may read (`agent_secrets.home`, `agent_secrets.workspace`): paths and patterns only, never a secret's value, a real host or an account id. Each tool's deny spelling is derived from it; the table is in the file's header. `.chezmoitemplates/agent-secrets/claude-read-denies` renders Claude's, the `Read(...)` rules of `permissions.deny`, and is called with `.agent_secrets` alone. Add a secret path to the list, never as a `Read(...)` line in the settings template. `tests/agent-secrets-test.py` holds the rendered `~/.claude/settings.json` to the list in both directions, restricts what an entry may contain, and holds the rendered `permissions.deny` to `tests/golden/claude/settings-deny-floor.json` line for line: that file is the whole deny list (Bash, Edit and Read), so adding or removing any deny, here or in the settings template, means the same change to that file in the same commit (the command is in the test's header). `agent_secrets` is defined in this file only; the test fails on a second definition under `.chezmoidata/` or in `.chezmoi.toml.tmpl`. Any change here changes agent permissions and goes through the security gate
- `.chezmoiscripts/` — provisioning scripts that run automatically:
  - `run_once_enable-sudo.sh.tmpl` — grants passwordless sudo (Linux)
  - `run_onchange_before_install-packages.sh.tmpl` — installs/updates all packages via Homebrew or apt
  - `run_onchange_after_00-setup-ssh-identity.sh.tmpl` — generates `~/.ssh/id_ed25519` if missing and maintains `allowed_signers`; the deployed git config signs every commit with that key, so the `00-` keeps it ahead of any other `after_` script (they run in target-path order)
  - `run_onchange_after_claude-agent-team-selftest.sh.tmpl` — self-test for the Claude agent team; its git commands ignore the global and system git config. Its header hashes `crew`, `settings.json.tmpl` with the secrets list (the file, and the data as this machine renders it) and the partial it renders from, `CLAUDE.md.tmpl` and each `agent-rules` partial, so a new partial needs a line there. It embeds `tests/golden/claude/settings-deny-floor.json` and fails when the deployed `permissions.deny` lacks one of its entries, which is what catches a machine-local `[data.agent_secrets]` in `~/.config/chezmoi/chezmoi.toml`; because of that include the template has to be rendered by chezmoi to be run by hand, not `sed`
  - `run_onchange_after_install-nerd-font.sh.tmpl` — Linux only (renders empty elsewhere): downloads the pinned Meslo Nerd Font release, verifies its sha256 and unpacks it into `~/.local/share/fonts/`; macOS gets the same font from the `font-meslo-lg-nerd-font` cask. Tested by `tests/nerd-font-test.py`
- `dot_claude/` — Claude Code configuration deployed to `~/.claude/` (settings, agents, hooks, `crew`, the status line):
  - `settings.json.tmpl` — `~/.claude/settings.json`. A template for one reason: the `Read(...)` denies at the end of `permissions.deny` are rendered from `.chezmoidata/agent-secrets.yaml`. Everything else in it is literal JSON and is edited in place; it renders the same on every machine, and a test that needs it as JSON reads chezmoi's render (`chezmoi execute-template --source . < dot_claude/settings.json.tmpl`)
  - `agents/` — the team: two leads (`orchestrator`, `solo`) and five specialists. `craft-engineer` is the one engineer for kept work: code, infrastructure and hardware
  - `reference/` — domain guidance `craft-engineer` reads on demand: `infrastructure.md` (IaC, cloud, provisioning, observability) and `hardware.md` (kernel, drivers, udev, firmware). Plain markdown, not agents, so it is kept out of `agents/`, where Claude Code would read each file as an agent definition. `settings.json` denies edits to the deployed copies, and the agent-team self-test checks both are there
  - `executable_statusline.sh` + `statusline-lib.sh` — the two-line status line under the prompt (`statusLine` in `settings.json`). Tested by `tests/statusline-test.py`
  - `mods/agent-row/` — a Claude Code mod (a plugin with a hooks module, TypeScript) that draws each agent's row in the agent list under the prompt; it replaced the `subagentStatusLine` command. `hooks/row.ts` is the row itself (pure functions), `hooks/register.ts` the `ui.render` hook that hands it to the engine. `settings.json` loads the deployed folder through `env.CLAUDE_CODE_PLUGIN_DIRS` (a path list: a second mod is appended with `:`). The manifest folder is `dot_claude-plugin` in source because it deploys as `.claude-plugin`, so the source folder is not loadable as it stands: `tests/agent-row-test.py` stages it under its deployed names and runs `claude plugin validate` and `claude plugin test` (the mod's own `tests/*.test.tsx`) on that copy. Once deployed, Claude Code writes its type declarations into `~/.claude/mods/agent-row/.claude-plugin/types/`, which the mod's `tsconfig.json` extends; chezmoi does not manage that folder
- `private_dot_codex/` — Codex CLI configuration deployed to `~/.codex/` (step 1.4 of `docs/codex-config-design.md`; the launcher and installer of step 1.2 are separate). Written against the Codex source at tag `rust-v0.172.0`; no Codex binary has run it. `tests/codex-config-test.py` holds every file here to §7.2 of the design and lists exactly what may ship (`SHIPS`): a new file under this folder is a decision, because every top-level `*.toml` is a configuration layer and a rules file can let a command out of the sandbox
  - `modify_private_config.toml` — a chezmoi modify template for `~/.codex/config.toml`, which Codex also writes to. It renders the managed config (`.chezmoitemplates/codex/config.toml`) and carries over only `trust_level` of each existing `[projects]` entry; everything else in the old file is dropped, and an old file that is not TOML fails the apply rather than being overwritten. Never add `sandbox_mode` to any layer: it switches the permission profiles and their denies off
  - `.chezmoitemplates/codex/config.toml` — the managed config itself, handed `os`, `keyring` and `agent_secrets` only. Three permission profiles (`envious-read`, the default; `envious-lead`; `envious-write`), each on a built-in base with its own network-off table and its own deny tables from `.chezmoitemplates/agent-secrets/codex-deny-tables`, which renders them from `.chezmoidata/agent-secrets.yaml`. The credential store is `keyring` on macOS and `file` on Linux unless the machine's chezmoi data sets `codex.keyring = true`
  - `solo.config.toml.tmpl` — the `codex -p solo` profile: three keys, no others
  - `rules/envious.rules.tmpl` — command rules (`forbidden` and `prompt` only; no `allow` until `crew` verbs exist)
  - `AGENTS.md.tmpl` — Codex's instructions: its own intro, **Git** section and hand-off, and the four `agent-rules` partials with `dict "harness" "codex"`
  - `app-server-daemon/settings.json` — switches the background server's remote control and self-updater off. Not in the design's list of what ships: at 0.172.0 that server, once started, runs the Codex install script hourly unless this file says otherwise, and `check_for_update_on_startup` does not reach it
- `.chezmoiignore` / `.chezmoiremove` — `docs/` is not deployed. The two documents that used to be are removed from `~/docs` by name; chezmoi does not remove an ignored target, so those two names are excepted from the ignore pattern
- `private_dot_config/` — application configs deployed to `~/.config/`:
  - `fish/` — Fish shell config, functions, conf.d integrations (chezmoi, mise, direnv, brew, docker, tide prompt), and Fisher plugin list
  - `git/readonly_config.tmpl` — git config template (injects `.email`)
  - `nvim/readonly_init.lua` — Neovim config
  - `ghostty/` — Ghostty terminal config, read-only like the two above because Ghostty never writes it: `config` includes `common`, then `?macos` and `?linux`, and `.chezmoiignore` deploys only this platform's file. `macos` is a comment only (Ghostty's macOS defaults already split with cmd+d and cmd+shift+d)
  - `iterm2/` — iTerm2 plist; its Default profile uses `MesloLGSNF-Regular`, the Nerd Font the cask installs
- `dot_local/bin/` — personal scripts deployed to `~/.local/bin/` (AWS helpers, Docker helpers, Kubernetes helpers, git utilities, etc.)
- `dot_local/private_share/templates/` — [copier](https://copier.readthedocs.io/) project templates for bootstrapping new scripts/projects
- `dot_zshrc` — Zsh config (primarily switches to Fish for interactive shells)
- `dot_m2/settings.xml` — Maven settings
- `dot_sbt/1.0/` — Global sbt plugins config
- `run_after_clean-up.sh.tmpl` — Runs last after all other scripts

## Shell setup

The primary interactive shell is **Fish** via the Tide prompt. `.zshrc` hands off to Fish for interactive use. Fish conf.d files handle tool integrations: `mise` (runtime version manager), `direnv`, `brew`, and `docker`.

Fisher plugins: `autopair.fish`, `tide@v6`, `franciscolourenco/done`.

## Templating patterns

- Use `{{ .chezmoi.os }}` to branch on `darwin` vs `linux`
- Package lists are iterated with `{{ range .packages.homebrew.brews }}` etc.
- Secrets/personal values (`email`, `username`) come from chezmoi data, not hardcoded
- The `include` function combined with `sha256sum` in script templates (e.g., the Fisher install script) forces re-runs when the referenced file changes
- Text shared between files lives in `.chezmoitemplates/` and is placed with `{{ template "<path>" <data> }}`. Pass a partial only the data it needs (`dict "harness" "claude"` for the agent rules), not `.`, when its output must not depend on the machine. A partial's own final newline is part of its output. `includeTemplate` on a source file does not see `.chezmoitemplates/`, so to re-run a script when a templated file changes, `include` the template and each partial it uses
- In a modify template (`modify_*` with `chezmoi:modify-template`), `{{ template "<partial>" }}` is not defined (chezmoi 2.74.1); place a partial with `includeTemplate "<path>" <data>`, and do the same inside any partial it reaches

## Copier templates

`dot_local/private_share/templates/` contains copier scaffolding templates. Use the `scaffold` wrapper (deployed to `~/.local/bin/scaffold`) instead of invoking copier directly:

```bash
scaffold                     # fzf picker with variable preview
scaffold list                # plain list of available templates
scaffold <template>          # scaffold into current directory
scaffold <template> <dest>   # scaffold into destination
```

Fish tab completion is wired up — `scaffold <TAB>` expands to template names. Override the templates directory with `TEMPLATES_DIR=/path scaffold ...`.

**Scala templates** (both use Scala 3.8, sbt 1.12, Java 21, Docker via sbt-native-packager, GitHub Actions):
- `scala-zio` — ZIO 2 + ZIO HTTP + ZIO Config (HOCON) + ZIO Logging/SLF4J
- `scala-pekko` — Apache Pekko typed actors + Pekko HTTP + PureConfig + scala-logging

Both ask for `project_name`, `description`, `github_username`, `author_name`, `author_email`. The package is derived as `io.github.<github_username>.<project_slug>` and the source tree is generated under `src/main/scala/io/github/{{github_username}}/{{project_slug}}/` using copier's Jinja2 directory-name rendering.

**Other templates:** `bash-script` (getopts, logging, arch detection, source guard; `use_colors` parameter injects ANSI variables and colored helpers), `python-subcommands`, `python_argparse`, `http-server`, `makefile-process`.
