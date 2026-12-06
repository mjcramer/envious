# Codex CLI configuration: design

Date: 2026-12-06 (PT). Status: **design, revision 5, reviewed: APPROVE WITH
CHANGES; the changes are applied and that pass is not yet reviewed.** Steps
1.1 and 1.3 are on `main`. Step 1.2 is built on
`agent/craft-engineer/codex-install-launcher` (84e700b) and **not merged**: it
lands only together with step 1.5 (section 7). Step 1.4 is built on
`agent/craft-engineer/codex-managed-config` (29e5d15 when I read it, still
being amended) and has had its security review, whose findings are recorded
in 7.2. Steps 1.5 and 1.7 are specified here.
Author: system-designer. Scope: a Codex CLI setup managed by this repo that is
"similar" to `dot_claude/`, with a four-role team.
Researched against Codex CLI **0.174.0** (released 2026-12-04) and OpenAI's docs as
fetched on 2026-12-05; sources are `[S1]`..`[S35]` in section 11. The version
step 1.2 pins, and the one the launcher's lists were read from, is **0.172.0**:
the starting point (N10). Compared with `main` at 08b33e7 and the step-1.2
branch at 84e700b.
This repo carries no `regulated: false` marker, so it is treated as regulated.
Revision 2 (f93c1f3) was reviewed by `security-reviewer`: **APPROVE WITH CHANGES**
for phase 1. Revision 3 applied those changes and was reviewed in turn
(3486429): **APPROVE WITH CHANGES**, the three departures below accepted, and the
conditions from that review are recorded at the steps they bind.
Step 1.2 was reviewed at 100ad46 and again at f964dd9, **APPROVE WITH CHANGES**
both times. 84e700b applies the one change the second review required; it has
had no whole-branch review, and gets one at the step-1.5 gate.
Revision 4 was reviewed at 59f0ccd: **APPROVE WITH CHANGES**, with ten
required changes, C1 to C10, which this text now carries. The reviewer then
passed that delta at ce8a87e with two corrections, D1 and D2, which are
applied below together with what building and reviewing step 1.3 found.
Those final corrections were reviewed and approved at d9497fc. The reviewer's
conditions on the order of work, all met: step 1.3 can start; step 1.4 once
C1 to C4 are in; step 1.5 once C5 to C10 are.
**Revision 5 was reviewed at b2fb267: APPROVE WITH CHANGES**, in two groups.
Group A (A1 to A8) has to be in this document before step 1.5 is built, and
Cramer has to have answered N19. Group B (B1 to B7) has to be in before the
step-1.7 gate, and `latest` waits on V30 and V31 besides. Both groups are
applied in the review pass listed below. **That pass was re-reviewed at
c0279bf: all of A and B confirmed, with four small amendments, R1 to R4,
and three build notes**, applied in the second table below; the
amendments themselves have not been reviewed. The `latest` change itself
asks nothing new of step 1.4. Section 7.2 does change, to record what
step 1.4 built and what its review found, and one of the review's changes
(A5) is a line for step 1.4's files, which by the reviewer's ruling
arrives on a follow-up branch through the gate.

## Review pass on revision 5

From the security review of b2fb267. Each row is a change the review
required, or an answer it gave that the design takes; the commit that
applied each one names it.

| # | What | Where |
|---|---|---|
| A1 | An unknown configuration key is ignored with a start-up warning, "Codex is ignoring N unrecognized configuration settings", not silently: the reviewer's correction to its own step-1.4 report. "A running daemon keeps its configuration" is relabelled as the engineer's unverified claim, and the daemon settings file as the engineer's addition | 7.2; 7.3, check 19; 7.4; risk 17 |
| A2 | `private_dot_codex/`, `.chezmoitemplates/codex/` and `.chezmoitemplates/agent-secrets/` are gate triggers as directories, with wherever the launcher's lists live | 6.2, rules 3 and 5; 7 |
| A3 | A floor file holds the launcher's refusals and what it lets pass, a test requires equality, the floor is a trigger, and a ruling's first line names what it lets pass | 6.2, rules 4 and 6; 6.3 |
| A4 | A changed help text on a word that passes holds the upgrade; it was a notice | 7.3, checks 1 and 20 |
| A5 | `~/.local/share/codex` joins the `read` extras of `envious-write`: a sandboxed `solo` in the home directory could have repointed `current` | 5.5; appendix A; V38 |
| A6 | A failed or unverifiable candidate no longer stops the self-test of `current`: the installer exits 0 and `selftest-codex` reports it afterwards. chezmoi stopping at a failing script is now run, not recalled | 6.2; 7.3 |
| A7 | The strict-configuration check tolerates, by name, keys a binary is too old or too new to know, since one managed file serves machines on different versions | 7.3, check 19 |
| A8 | The source files a ruling re-reads for the daemon and the updater, and the schema diff from the tag's tree | 7.4 |
| B1 | `--certificate-github-workflow-trigger push` in the verification | 6.2; V30; appendix A |
| B2 | An append-only install log that is never pruned | 6.2; 5.5 |
| B3 | No primary source for `cosign`'s own release identity means the pin cannot be vouched and `latest` stays off | 6.2 |
| B4 | The tag lookup runs from an empty directory with repository discovery off | 6.2 |
| B5 | What `skip` does to an installed version, and one line when the installed release is withdrawn upstream | 6.2; 7.3, check 24 |
| B6 | The checker's environment for the binary is built from nothing; the daemon trace checks run again after the probes | 7.3 |
| B7 | `latest` is not switched on with a denylist launcher and no limit on the distance from the last source reading | 8; 7; 7.4 |
| - | Not adopted, on the reviewer's answer: `--strict-config` on every start | 6.3 |
| - | `--no-daemon` goes in root position; the checker confirms each form takes it | 6.3 |
| - | The checker file's hash replaces the hand-bumped suite number in `surface_sha256` | 6.3 |
| - | V31's first command forms and the fallback order; V30 settles where `cosign`'s roots of trust come from | 7.3, check 19; 6.2; 9 |
| - | The reviewer's recommendation recorded beside each of N17 to N21, all still open; N9 and N16 confirmed as recorded | 8 |
| - | The allowlist launcher designed as an option for step 1.5, pending N19 | 6.3.1; V39 |

Where I read the review differently from its words, or went past them, the
text says so at the place: the second half of A6 (a failed candidate is
checked again at each interval), B5 (a version on `skip` that is installed
is moved off, or refused, where the review asked only that the behaviour
be stated), and the alternatives to a pinned `--trusted-root` under V30.
The re-review accepted all three.

From the re-review at c0279bf:

| # | What | Where |
|---|---|---|
| R1 | Allowlist launcher only: a detached flag value that equals a command word refuses, and the message says to write `--flag=value`. It keeps the cushion the denylist has when the launcher's arity and the binary's differ | 6.3.1, walk rules 2 and 3 |
| R2 | The judged help texts are in the repo beside their digests, with a test that recomputes the digests; `JUDGED_HELP` and the judged approval values are in the floor's *passes* half in both variants; `tests/golden/codex/` is a gate trigger; the first ruling that records the digests is part of the 1.5 PR | 7.3, check 1 and "done when"; 6.2, rule 6; 6.3.1; 7 |
| R3 | Which install results make `selftest-codex` exit 1: integrity failures do; unreachable, too young, held and an unvouched `cosign` do not | 6.2; 7.3 |
| R4 | "A running server keeps the configuration it started with" is labelled unverified in the summary table too | "From the security review of step 1.4", below |
| - | Build notes, not conditions: word-like means ASCII; what an empty token is; no second `--no-daemon` | 6.3.1 |
| - | The reviewer's ruling on the two lines owed to step 1.4's files | 7, "Next task" |

Two places in R3 go past the reviewer's words, and say so here: the table
in 6.2 names every result, so `withdrawn` and `skipped` are placed with
the results that do not exit 1 and a malformed pin with those that do; and
a network fault inside `cosign` is recorded as `unverified`, not as
`unreachable`, because the installer cannot tell it from a refusal.

## What changed in revision 5

One design change, Cramer's decisions of 2026-12-06, and four items carried
from the last review.

**The design change: Codex follows the latest release, and the installer
verifies it.** Cramer answered D7 with "latest release", and on 2026-12-06
asked why a person has to verify each version. Revision 4 had him run
`cosign` by hand for every version. Now:

| What | Where |
|---|---|
| `latest` is the default mode from step 1.7. The installer finds the newest stable release at least `min_age_days` old, runs `cosign` itself with a binary pinned by hash, and takes the release's age from the signature, not from GitHub | 6.2 |
| What he still vouches for by hand, once and not per version: the `cosign` pin and the signer's identity, in a commit of his own | 6.2 |
| `hold` stays, as a pin on one version. From step 1.7 it uses the same automatic signature check; `verified_sha256` by hand goes away for Codex | 6.2 |
| The new binary is checked before `current` moves, in both modes. A failure, or an item nobody has judged, leaves the old version running and prints one line | 6.2, 7.3 |
| The launcher's lists are not tied to a version. A binary starts only with a record that its own surface was compared with the lists as they are now; the record carries a digest of the lists | 6.3 |
| The self-test becomes a deployed checker that takes the binary to check, with three results: pass, held, fail. The version-equality check (old check 14) is gone | 7.3 |
| What a version change needs from a person: a ruling, only when something is held. What automatic checking cannot catch, and the residual risk | 7.4 |
| What an attacker who controls a GitHub release, or the network path, can and cannot do | 6.2 |
| macOS: the cask already follows the latest release, with no delay and nothing to fall back to. Reconciled with N11; an optional step 1.8 gives the Mac the same behaviour as Linux | 6.2, N18 |
| Build plan: what joins step 1.5, and the new steps 1.7 and 1.8 | 7 |

**Three findings that change what "automatic" can mean.** All from files
fetched on 2026-12-06 (the evidence labels are in section 7):

1. **Codex ships a stable release about every three days**: seven between
   2026-11-13 and 2026-12-04 (observed). With a 7-day delay the newest
   release is almost never old enough, so the installer has to look past it.
2. **Nearly every release switches something on.** Between 0.172.0 and
   0.174.0 the features on by default went from 74 to 79, among them
   `daemon_updates`, new in 0.173.0 and on by default; 0.174.0 adds the
   flags `--cloud` ("Open the session on Codex Cloud") and `--env` (source,
   verbatim). So an upgrade will be held for a ruling at most releases. What
   revision 5 removes is the signature work and the waiting on a person for
   releases that add nothing; it does not remove judging new behaviour.
3. **The config schema gains 8 to 17 keys per release** (observed: the
   release's `config-schema.json`, three releases). Holding on every new key
   would hold every release for keys that are inert, so the design holds on
   features that are on and on a managed key the new version rejects (N17).

**Cramer's decisions, 2026-12-06.** He said "use reasonable defaults for
everything else"; N9 to N16 are recorded in section 8 as decided by him by
default, with the default the orchestrator told him it was taking. D7 moves
to the answered list. D4 and N1 to N8 stay open. New open items: N17 to N21
(8). New probes: V30 to V39 (9); V30, the pinned `cosign` on a real bundle,
and V31, whether the binary can be made to reject a key it does not know,
are what step 1.7 waits for.

**Carried from the last review:** the evidence label on what a `Read` deny
reaches (3.5); the stale "not reviewed" status lines; two more files named as
gate triggers beside `agent-secrets.yaml` (6.2, 7); three notes for the 1.4
gate (7.2).

**From the security review of step 1.4**, which was built while this
revision was written. The findings were passed to me by the orchestrator; I
have not seen the review's text. Their evidence is the review's reading of
the Codex source at `rust-v0.172.0`, and nothing was run on a binary. Where
I checked a point myself, in the source or in the released schema, the text
says so.

| What | Where |
|---|---|
| **Codex can update itself unattended, outside `check_for_update_on_startup`**: a default start launches a background server whose updater runs OpenAI's installer on a timer; a plain start attaches to a server already running. That such a server keeps the configuration it started with is the engineer's claim, not verified by the review; the design treats it as true. What 1.4 ships against it | 7.2, item 3a |
| This is a second update channel beside the one this revision designs. It stays off, in four places, and the checker fails on any sign of it | 6.2; 7.3, check 21; risk 16 |
| Launcher, at step 1.5: adds `--no-daemon`, refuses `agents`, refuses a `HOME` that is not the account's home, digests the daemon's settings file. `--strict-config` on every start was proposed by me and is not adopted (the review of revision 5) | 6.3 |
| Codex ignores a configuration key it does not know, so a renamed key fails open. How the pre-switch check knows the managed keys still take effect, and what is left if `--strict-config` does not work as its help says: step 1.7 now waits on V31 | 7.3, checks 18 and 19; 7.4; risk 17 |
| Run probes the review requires: a denied home path in each profile on each system; `mv .env x && cat x`; `env` with a sentinel from the login profile; the `read` extras with home as the workspace | 7.3, check 22; V35 to V38 |
| `allow_login_shell` defaults to true: an open decision, conservative default `false` | N21 |
| Recorded facts: `~` keys accepted (V29, from source); a profile extends only `:read-only` and `:workspace`; `:workspace` also writes `TMPDIR` and `/tmp`; `inherit = "all"` with `include_only`; `commit_attribution` is not a key; `includeTemplate` in modify templates; the Codex wording of the `regulated: false` marker | 7.2; appendix A |
| The `shell_environment_policy` draft in appendix A was wrong (`inherit = "core"` could not deliver the kept list) and is corrected | A |
| macOS: which binary the launcher runs, and that the unpinned cask is an update path outside the launcher | 6.2 |
| Files already in `~/.codex` are refused by the checker, not removed | 7.2; 7.3, check 23 |
| Kept as unverified: remote-control state in the SQLite database; the Linux `**` denies as a scan made once | 7.2; 9 |
| Future work on the Claude side, recorded only: a list of paths agents may not write | 3.5 |

## What changed in revision 4

Three inputs: step 1.2 as built, the two security reviews of it, and the Claude
team's merge of the infrastructure and hardware specialists into
`craft-engineer`. Facts about 1.2 are from the branch's code and tests at
84e700b (its suite passes there: 369 checks, run from an export of the branch).

| What | Where |
|---|---|
| Step 1.2 as built: the archive layout, `<version>-<sha12>` install directories, `verified_sha256` in place of a verified flag, `hold` as the only mode built, an installer in Python that runs no probes | 1, 6.1, 6.2, A |
| **Design change:** probes run after the switch of `current`, not before. Kept for `hold` mode; probe-before-switch is a precondition for `latest` | 6.2 |
| The launcher as built: its refusal sets, the `-c` key allowlist, the environment refusal, what the config digest covers and what it does not, the record format | 6.3 |
| What the reviews of 1.2 require of step 1.4 and step 1.5, the items no one has verified, and the version-bump checklist | 7.1 to 7.4 |
| Step 1.2 merges only together with 1.5 | 7 |
| Gate rules for `packages.codex` and `packages.cosign` | 6.2 |
| Phase 2: `crew` builds an environment with no `CODEX_*` in it; the launcher's prefix rule is not loosened | 3.4 |
| The self-test is renamed so that it runs after the installer (chezmoi runs after-scripts in name order) | 6.1, 7.3 |
| How one secret-list entry becomes each tool's deny spelling | 3.5 |
| New open items: `mcp logout` (N9), which version to verify (N10), macOS and the version whose source was read (N11), proxy, certificate and log variables (N12); probes V26 to V28 | 8, 9 |
| The Claude team is five specialists with one engineer; stale role names and "in progress" notes fixed | 4, 5.1, 5.7, 7 |

**Review pass (same revision, after the review at 59f0ccd).** The probe-order
change and the self-test's name were accepted as written. Applied:

| Change | What | Where |
|---|---|---|
| C1 | The modify template copies only `trust_level` from a `[projects]` entry; the self-test fails on any other key there | 7.2, 7.3 check 15, 6.3 |
| C2 | No review ruled on `KNOWN_FLAGS`; `--oss`, `--local-provider`, `--worktree` to be refused (N13); `oss_provider` absent from the managed files | 6.3, 7.2, 7.3 check 1 |
| C3 | An update that can run unattended fails the 1.4 gate; the daemon question stated in full | 7.2, V27 |
| C4 | Three over-claims about the launcher corrected: eight unruled subcommands pass, a missing `config.toml` is not refused, the `default.rules` check has gaps | 6.3 |
| C5 | An unruled subcommand is refused until ruled; provisional rulings on the eight (N15) | 7.3 check 2, 7.4 |
| C6 | Three hidden `login` flags to be refused | 6.3, 7.4 |
| C7 | The self-test fails on any `allow` in `default.rules`; whether the launcher does too is N14 | 7.3 check 16, 3.9 |
| C8 | The record is for the home that was probed; `SKIP` only for a missing binary; an empty `macos_team_id` fails | 7.3, 6.2 |
| C9 | The provenance test restated with its limit, extended to `macos_team_id` and `signing.*`; two more gate triggers | 6.2, 7.1, 7 |
| C10 | Hidden aliases are a source-reading item; N12's list completed; V27 needed at 1.4 and 1.5 | 7.3 checks 3 and 11, 8, 9 |

Also folded in, each marked **(review, recommended)**: S1, S2, S4, S5, S6, S7,
S8 and the first half of S3. Statements about Codex now carry the reviewer's
evidence labels (section 7). New open decisions: N13, N14, N15.

**Final corrections (same revision, after the reviewer passed the delta at
ce8a87e).** Not reviewed.

| Source | What | Where |
|---|---|---|
| D1, re-review | A second home that copies the managed files starts on `~/.codex`'s record. The 1.5 launcher change refuses a `CODEX_HOME` that does not resolve to the default home | 6.3, 7.3 |
| D2, re-review | The provenance test needs both halves: first-parent non-merge commit, and his author and committer addresses | 6.2 |
| Re-review, not conditions | Check 2 also compares the verbs under allowed subcommands; `help` and `execpolicy` are provisional; more source recorded as read; the `agent-secrets.yaml` trigger is applied by hand until 1.5 | 7.3 check 2, 7.4, 6.2 |
| Step 1.3 | `settings.json` is a template rendering 59 `Read(...)` denies from the list, on every OS; the deny floor is the whole deny list, held by equality; both spellings of the `.git/crew` guard; matcher facts with their evidence; the Claude workspace globs are scoped to the session's tree (follow-up before 1.5; N16) | 3.5, 3.8, 7.1 |
| Step 1.3 | The deny tables are written out in every Codex profile and none is left to `extends`; `~`-rooted filesystem keys are verified by 1.4 (V29) | A, 7.2, 9 |

## What changed in revision 3

As written on 2026-12-05; its role counts predate the `craft-engineer` merge.
Two inputs: Cramer's decision to try a smaller team, and the security review.

| Input | What changed | Where |
|---|---|---|
| **Four roles**: lead, engineer, reviewer, solo | Seven specialists became two launched roles. One section says how infra, hardware, spike, design and incident work are covered and what adding a role takes. Two role profiles instead of seven; four shared role texts instead of nine | 5.1, 4, 6.1, 7 |
| **R1** (critical): `allow` runs outside the sandbox | The `allow` rule on `git add/commit/fetch` is gone, and so is the one on read-only `gh`. **The only `allow` rules are six `crew` verbs.** Commits are made by `crew` (`crew commit`, the supervisor's leftovers commit); fetch is `crew fetch`. V5 is retired | 3.1, 5.4, B |
| **R2**: secrets and environment | Command environment is an allowlist; agent sockets and credential variables are always dropped; the secret-path list grew from 12 to about 45 entries and lives in one data file with a two-way parity test | 3.5, A |
| **R3**: install integrity | Signature check is mandatory and fail-closed on Linux. Until the signing identity has been read from a real bundle (V16) the version is **held at one Cramer verified by hand**. After that: newest stable release at least 7 days old. Safe unpacking, `bwrap` provenance, AppArmor profile only, macOS team-ID check | 6.2 |
| **R4**: probe gate at launch | `~/.local/bin/codex` is a launcher that refuses a binary with no recorded probe pass | 6.3 |
| **R5**: project-level `.codex/` | Self-test and launcher refuse a trusted project that has `.codex/`; `crew` refuses to launch into a workspace that has one; six more paths are gate triggers | 3.6 |
| **R6**: allow-list test | The config test accepts an `allow` only on a listed `crew` verb | 7 |
| Hooks off for `crew`'s git calls | One hardened git wrapper; LFS and secret scanning handled explicitly | 3.4 |
| `crew` as the privileged component | A nine-point contract with a test per point, built and reviewed **before** any `allow` rule ships | 3.4 |
| Cross-tool exposure | Claude-side deny entry, `crew` deployed read-only, `chezmoi verify`; residual risk stated | 3.8 |
| Probes | V19-V25 added; three gating lists | 9 |
| Data at rest and egress | History off, run logs pruned, web search off, a compliance checklist | 3.5, 9 |
| Decisions not yet answered | Designed to the conservative position, one "assumed, open" table | 8 |

Three things I could not make fit as asked. The reviewer accepted all three,
with the conditions recorded in 3.4, 3.5 and 9:
the review's "refuse if `pushInsteadOf` is set in any scope" collides with the
`pushInsteadOf` this repo deploys on purpose (3.4, point 3); "keyring where one
exists" is only the safer choice if V19 comes out well (3.5); and the secret
list cannot be identical for both tools (3.5).

## Conclusions

1. **Four roles, two of them launched.** The lead (plain `codex`, the
   orchestrator) launches an `engineer` in its own workspace and a `reviewer`
   that cannot write. `solo` is Cramer's own single-agent session. Each launched
   role is a separate headless `codex exec` process started by `crew`, because
   native Codex subagents share the parent's directory and sandbox [S12].
2. **No profile has the network or a writable `.git`, and nothing but `crew`
   leaves the sandbox without a prompt.** Six `crew` verbs are allowed by rule;
   two more (`push`, `pr`) always prompt. No `git`, `gh`, interpreter or build
   tool is ever on the allow list.
3. **`crew` is now the privileged component and is designed as one**: its own git
   environment and config, hooks off, the repository found from recorded state,
   the push URL pinned, every argument validated, the caller's role taken from
   the process tree. That contract is built, tested and reviewed first
   (step 2.1), before the verbs that depend on it.
4. **Boundary, gate, speed bump.** The OS sandbox is the boundary. `crew` is a
   gate we own and test. Codex's command rules are a speed bump: when one fails
   to match, the command lands back in the sandbox and, if it needs the network
   or `.git`, in front of Cramer.
5. **Linux installs are signature-checked or they do not happen, and from step
   1.7 the installer does the checking (revision 5).** "Latest" (his answer to
   D7) becomes the default: the newest stable release at least 7 days old,
   verified by the installer with a `cosign` pinned by hash, checked before
   the switch, with the old version kept when anything fails or is unjudged.
   He vouches once for the `cosign` pin and the signer's identity, not for
   each version. Until step 1.7 is built the installer is as step 1.2 built
   it: `hold` only, acting only when `verified_sha256`, which he fills in
   himself, equals the pinned hash. Today that is empty, so nothing installs.
6. **One source for the rules and for the secret paths.** Rule sections and the
   four shared role texts render from chezmoi partials with byte-identity tests
   for the Claude output. Secret paths come from `.chezmoidata/agent-secrets.yaml`.
7. **What he loses against the Claude team** is unchanged from revision 2 and
   larger with one generalist: a headless engineer cannot use the network, so
   infrastructure and hardware work that needs live state stays with the Claude
   team or an interactive session (5.1, 5.7).
8. **Findings that differ from the original brief** (unchanged): `codex` is in
   `packages.yaml` as a Homebrew cask (line 68), so macOS already installs it;
   `docs/` is not in `.chezmoiignore`, so this file deploys to `~/docs/` (N6).
9. **The launcher is built and cannot merge alone.** Without the self-test
   nothing writes a probe record, so the launcher refuses every start. Steps
   1.2 and 1.5 land in one PR (section 7).

## 1. What Codex supports today

From a primary source unless marked. Unconfirmed items are in section 9.

| Area | Finding | Source |
|---|---|---|
| Docs location | `developers.openai.com/codex/*` 308-redirects to `learn.chatgpt.com/docs/*` | observed 2026-12-05 |
| Config | `~/.codex/config.toml` (`CODEX_HOME` moves it). Layers, lowest first: user config, profile file, **trusted project `.codex/config.toml`**, CLI `-c`/flags | [S2] |
| Profiles | One file per profile, `~/.codex/<name>.config.toml`, selected with `--profile/-p` (since 0.134.0) | [S2][S14] |
| Instructions | `~/.codex/AGENTS.md`, then one file per directory from the project root to cwd; 32 KiB cap. `developer_instructions` is injected before `AGENTS.md` | [S3][S4] |
| Sandbox | `read-only`, `workspace-write`, `danger-full-access`. In `workspace-write`, `.git` (including a linked worktree's gitdir), `.codex`, `.agents`, `.aws` under a writable root are read-only and the network is off. macOS Seatbelt; Linux `bwrap` + seccomp | [S8][S10] |
| `bwrap` on Linux | "Codex uses the first `bwrap` executable it finds on `PATH`. If no `bwrap` executable is available, Codex falls back to a bundled helper". A missing or unusable one produces "a startup warning" | [S10] |
| Approvals | `approval_policy`: `on-request`, `never`, `granular`. `approvals_reviewer`: `user` or `auto_review` | [S1][S8] |
| Permission profiles (**beta**) | `[permissions.<name>]`: `extends`, `filesystem` entries `read`/`write`/`deny`, `network`. Selected by `default_permissions`. **Ignored if `sandbox_mode` or `--sandbox` appears in any layer** | [S1][S9] |
| Command rules (**experimental**) | Starlark `prefix_rule(...)` in `~/.codex/rules/*.rules`. `allow` runs the command **outside the sandbox** without asking; `prompt`; `forbidden`; strictest match wins. Argv prefixes only. A script with redirection, substitution, variables or globs is judged as one opaque command | [S5][S6] |
| Non-interactive | `codex exec`: prompt as argument or stdin; "by default ... runs in a read-only sandbox"; `-o`, `--json`, `--output-schema`; `codex exec resume <id>`. A run that cannot surface an approval fails that action | [S12][S24] |
| Hooks | On by default; a changed hook file is skipped until re-trusted | [S11] |
| Subagents | `~/.codex/agents/<name>.toml`. They inherit the parent's sandbox, approvals and directory | [S12] |
| Auth | `codex login`. `~/.codex/auth.json` is plaintext unless `cli_auth_credentials_store` selects the keyring | [S16][S24] |
| Release contents | `codex-package-<triple>.tar.gz` (triples `x86_64-unknown-linux-musl`, `aarch64-unknown-linux-musl`) holds exactly `bin/codex`, `bin/codex-code-mode-host`, `bin/codex-exec-server`, `codex-path/rg` and `codex-package.json`, plus `codex-resources/`, whose contents differ by release (the bundled `bwrap`, the voice runtime). About 200 MB packed in 0.172.0 | [S25]; the installer's header, which cites `scripts/codex_package/layout.py` and `third_party/voice/assemble_package.py` in openai/codex. I have not read those two files |
| Release integrity | Each asset has a `digest: sha256:...` in the GitHub API. OpenAI's installer checks SHA-256 only, unpacks with a plain `tar -xzf`, and does not filter prereleases itself | [S25][S27] |
| Release signing | Linux binaries and the Linux package archives are signed keyless with `cosign` by `.github/workflows/rust-release.yml`, triggered by tags `rust-v*.*.*`; bundles are `<asset>.sigstore`, in cosign's old bundle format. macOS binaries are code-signed and notarized; the macOS assets have no `.sigstore` bundle. **No verification identity is published**; the one in two real bundles is as derived (6.2) | [S26][S28][S32][S33] |
| Release cadence | Seven stable releases in 21 days (0.169.0 on 2026-11-13 to 0.174.0 on 2026-12-04), one of them a patch release (0.169.1, 4.6 days after 0.169.0). About twelve prereleases a day: 29 of the 30 newest releases on 2026-12-06 were alphas. Each release has 194 assets | [S32], observed 2026-12-06 |

## 2. Mapping: Claude setup to Codex

D = maps directly, C = maps with changes, N = no equivalent (and what replaces it).

| Claude piece | Codex | |
|---|---|---|
| `~/.claude/CLAUDE.md` | `~/.codex/AGENTS.md`: shared sections from the same partials, intro and **Git** section written for Codex | C |
| Repo `AGENTS.md` / `CLAUDE.md` | Read natively; `project_doc_fallback_filenames = ["CLAUDE.md"]` | D |
| `regulated: false` marker | `crew regulated` runs the lookup; `crew integrate` uses it (step 3.3). Until then a Codex session never decides it from the marker: every repo is regulated unless Cramer says otherwise in the session (7.2) | C, now code; written in phase 1 |
| `defaultMode: auto` | `approval_policy = "on-request"`, reviewer `user` (D3), plus the sandbox | C |
| `permissions.allow` (71 `Bash(...)` prefixes, `Edit(**)`, `Read(**)`) | Unnecessary: nothing inside the workspace asks. The only `allow` rules are six `crew` verbs | C, inverted |
| `permissions.ask` (16) | `prompt` rules; all of them also stop at the sandbox | D |
| `permissions.deny`, prefix-shaped, 28 of 81 command entries | `forbidden` rules | D |
| `permissions.deny`, glob-in-the-middle, 53 of 81 | **No rule can say this.** Raw `git push` forbidden, the only push path is `crew push`, and every other spelling falls to the network-off sandbox | N, backstopped |
| `deny` on `Read(...)` of secrets (15) | `deny` entries in the permission profiles, from `agent-secrets.yaml`; applies to shell reads too | C, stronger, beta |
| `deny` on `Edit(~/.claude/**)` (9 entries) | Sandbox: `~/.claude` and `~/.codex` are outside every writable root | D, stronger |
| Hook `title.py`, bell on Stop | `tui.terminal_title`, `tui.notifications` | C |
| Hooks `WorktreeCreate` / `WorktreeRemove` / `SubagentStop` | None. `crew codex start` creates the workspace; its supervisor commits leftovers | N, replaced |
| `statusLine` script; `agent-row` mod | `tui.status_line` built-ins; `crew codex status` | C / N |
| `"agent": "orchestrator"` | The base config carries the orchestrator text, so plain `codex` is the lead | C |
| `agents/*.md` `model`, `effort` | `model` unset, `model_reasoning_effort` per profile (D6) | D |
| `agents/*.md` `tools`, `isolation`, `memory` | Read-only profile for the reviewer; `crew codex start`; no memory | C / N |
| Orchestrator, craft-engineer, security-reviewer, solo | lead, `engineer`, `reviewer`, `solo`, from the same role texts | C |
| spike-engineer, system-designer, incident-responder | Not in Codex (5.1) | N |
| Orchestrator: security gate, integrate, push, PR | `crew review`, `crew integrate`, `crew push`, `crew pr` | C, now code |
| Orchestrator: small changes it makes itself | Not available: the lead cannot write | N |
| `crew list / path / diff / clean` | Unchanged | D |
| No AI attribution | The written rule; `crew` writes the commits from phase 2. `commit_attribution` is not a key at 0.172.0 (7.2), so no setting does this | C: written, then code |

## 3. Safety posture

### 3.1 The principle

```
approval_policy     = "on-request"
approvals_reviewer  = "user"
default_permissions = "envious-lead"    # plain `codex`: the lead (phase 3)
```

| Permission profile | Used by | Writes | Network | Secrets |
|---|---|---|---|---|
| `envious-lead` | the lead | only the briefs directory (5.5) | off | denied |
| `envious-read` | `reviewer`; plain `codex` until phase 3 | nothing | off | denied |
| `envious-write` | `engineer` (rooted at its workspace), `solo` (rooted at its directory) | the workspace, not `.git` | off | denied |

No layer sets `sandbox_mode` and nothing passes `--sandbox`: either one silently
drops the permission profile and its deny entries [S9]. The launcher refuses
those flags (6.3).

An agent has exactly two ways to affect anything outside its sandbox:

1. **A `crew` verb allowed by rule** (5.4). It runs unsandboxed, so it is written
   to the contract in 3.4.
2. **An approval prompt that Cramer answers.** A headless role has no one to ask,
   so for it this path does not exist.

There is no third way. Revision 2 had one, an `allow` on `git add`, `git commit`,
`git fetch` and read-only `gh`. The review showed why that was wrong: `allow`
means unsandboxed, so `git fetch --upload-pack=<cmd>` runs a command,
`git commit` runs the repo's hooks, `git commit -F <file>` reads a denied file,
a fetch URL carries data out, and the read-only roles could write `.git`.

### 3.2 Why not give the lead the network

| Option | What holds the line | Verdict |
|---|---|---|
| **P1. No network anywhere; `crew push` is the push path, behind a prompt (chosen)** | Sandbox for everything else; `crew`'s checks; Cramer's keypress | The refspec and URL are built by code |
| P2. Raw `git push` as a `prompt` rule | Cramer reading every push command | Nothing checks the target |
| P3. A lead profile with network and writable `.git` | Prefix rules only | Every gap in section 2 returns. Rejected |
| P4. P1 with `crew push` as `allow` | `crew` alone | His stated rule (D2). Not shipped: the flip is his own edit (N2) |

### 3.3 Pushing (D2)

`crew push <name> --deploy-check "<finding>"` is the only push path. It takes no
remote, no refspec and no flag that reaches git. Before pushing it checks, and
refuses on any failure:

1. The caller is the lead (3.4, point 6).
2. `<name>` matches `^[a-z0-9][a-z0-9._-]{0,60}$` and
   `git check-ref-format refs/heads/cramer/<name>` accepts it. The target is
   always `refs/heads/cramer/<name>`, so it can never be the base or `main`.
3. The source is the integration branch `agent/orchestrator/<task>` in
   `<repo>.orchestrator`, clean, and
   `git log --first-parent <his-branch>..HEAD` lists only merge commits whose
   second parent has a recorded `APPROVE` (or, in a marked repo, a recorded
   waiver).
4. The remote: `origin`'s URL passes the pinning in 3.4, point 3.
   `git ls-remote --exit-code --heads <url> cramer/<name>` exits 2, or `crew`
   itself pushed that branch for this task. Never `--force`, never `+`.
5. Deploy exception, the mechanical half: if the integration diff touches a CI/CD
   definition (`.github/workflows/`, `Jenkinsfile`, `.circleci/`, `.buildkite/`,
   `atlantis.yaml`, `.gitlab-ci.yml`) it does not push and prints the command for
   Cramer. The other half is the lead's judgement, passed as `--deploy-check`,
   which `crew` prints (control characters stripped) and records.
6. Secrets: a `gitleaks` pinned by version and SHA-256 scans `<his-branch>..HEAD` with a config `crew`
   supplies, not the repo's. A finding refuses the push and prints it redacted.
   This replaces the secret-scan hooks that hooks-off disables.
7. Git LFS: if the pushed range touches a path whose attributes set `filter`,
   it refuses and prints the commands for Cramer. An explicit `git lfs push`
   step can replace the refusal later; refusing is the first cut.

Then it runs, with hooks off,
`git push <resolved-url> agent/orchestrator/<task>:refs/heads/cramer/<name>`
and prints the first-parent log, `git diff --stat`, and his unpushed commits that
rode along.

`crew pr <name>` runs
`gh pr create --repo <owner>/<repo> --head cramer/<name> --base <base> --fill`
for a branch `crew` pushed, with the owner and repository taken from the pinned
URL, so `gh` cannot resolve a different one. **Every PR is a harness prompt Cramer answers.** There is
no `crew` verb that merges a PR.

| Threat | Speed bump | Boundary |
|---|---|---|
| Raw `git push` to `main`, force push, remote delete | `forbidden` rule on `git push` | No network in any sandbox. A spelling the rule misses reaches the remote only if Cramer approves the prompt |
| Push to the wrong ref or the wrong remote through the allowed path | - | `crew push` builds the refspec and the URL; checks 2-4 |
| A specialist pushes or integrates | Rules are global, so its `crew push` would prompt too | Check 1; a headless role's prompt fails closed |
| A planted `crew` earlier on `PATH` | - | The rules name the absolute path of `~/.claude/bin/crew`, which no sandbox can write |
| PR merge | `forbidden` on `gh pr merge`; `gh api` prompts | No network; no `crew` verb |
| PR opened without his yes | - | `prompt` rule; and without the rule, no network |
| A push that triggers a deploy | Check 5 | None for "this workflow deploys": the lead's judgement, written |
| Workspace content runs as a git hook during push, merge or commit | - | Hooks off in every git call `crew` makes (3.4) |

**Remaining exposure, plainly:** Cramer approving a raw networked command (the
lead is told never to ask for a raw `git push` or `gh pr`, and he should refuse
one); a bug in `crew`; the rule engine, which is experimental and has an open bug
that skips rules for scripts containing `~` or `$HOME` [S7] (a skipped `allow`
means a prompt; a skipped `forbidden` means the sandbox decides); and his own
unpushed commits, which ride along ungated as today and are listed.

### 3.4 `crew` as the privileged component

Everything `crew` does for a Codex agent runs outside the sandbox on that
agent's word. The contract below is step 2.1: built, tested in
`tests/crew-priv-test.py` with hostile fixtures, and reviewed before any verb
that uses it gets a rule. `crew` stays one Python file; machine-specific values
(absolute paths of `git`, `gh`, `ssh`, `gitleaks` and the launcher; allowed push
owners) come from `~/.config/crew/config.toml`, rendered read-only by chezmoi.

**One git wrapper, `priv_git()`, for every unsandboxed git call:**

```
env:   built from nothing: HOME, USER, LANG, PATH=<fixed system dirs>,
       GIT_CONFIG_GLOBAL=~/.config/crew/gitconfig, GIT_CONFIG_NOSYSTEM=1,
       GIT_CEILING_DIRECTORIES=<parent of the work tree>, GIT_TERMINAL_PROMPT=0,
       GIT_EDITOR=true. Nothing inherited; no caller GIT_* survives.
argv:  <abs git> --no-pager --git-dir=<recorded> --work-tree=<recorded>
       -c core.hooksPath=/dev/null -c core.fsmonitor=false
       -c submodule.recurse=false -c protocol.ext.allow=never
       -c core.sshCommand="<abs ssh> -o StrictHostKeyChecking=yes"
       <subcommand> ...
flags: --no-verify on commit, merge and push; --no-edit on merge;
       --no-ext-diff --no-textconv on any diff; --no-recurse-submodules on
       fetch and push; --end-of-options before every caller-derived value.
```

`~/.config/crew/gitconfig` is deployed by chezmoi and holds identity and commit
signing only (the same values as the main git config; a test keeps them equal).
It has no `filter`, no `url` rewrite, no credential helper, no alias. Commits
`crew` makes are therefore signed with Cramer's key, as agent commits are today.

| # | Point | Design | Test (refuses or holds) |
|---|---|---|---|
| 1 | Environment | `priv_git()` above. `gh` and the `codex` child get the same treatment: an allowlisted environment that `crew` builds, never the caller's | A caller exporting `GIT_DIR`, `GIT_SSH_COMMAND`, `GIT_CONFIG_COUNT`, `GIT_EXEC_PATH`, a fake `git` first on `PATH`: none takes effect |
| 2 | Repo discovery | The repository and work tree come from `crew`'s records: the run record for a specialist, the session record's launch directory for the lead (point 6). Never the calling command's directory. The workspace's gitdir must resolve under the recorded common dir | A call made from another repository, from a nested repository inside the workspace, or with a symlinked `.git`: acts on the recorded repository or refuses |
| 3 | Remote pinning | See below | See below |
| 4 | Arguments | Role from a fixed table (`engineer`, `reviewer`). Task `^[a-z0-9][a-z0-9-]{0,47}$`. Branch `^agent/[a-z0-9-]+/[a-z0-9._-]+$`, no `..`, resolved with `rev-parse --verify --end-of-options`. `<name>` as in 3.3. No argument may begin with `-`. Nothing is passed through to `git`, `gh` or `codex` | Option-shaped names, `..`, `@{...}`, a tag or SHA where a branch is expected, an unknown role, an extra argument |
| 5 | Brief files | `realpath` inside `~/.local/state/crew/briefs/<repo>/`; opened with `O_NOFOLLOW`; a regular file; at most 64 KiB; valid UTF-8. `crew` copies it into the run record and passes the copy on stdin | A symlink to a secret, a path outside the directory, a FIFO, an oversized file |
| 6 | Role check | On every lead verb and on `commit`. The role comes from the process tree: the launcher records `{pid, start time, profile, directory}` for each Codex session, the supervisor does the same for each run, and `crew` takes the nearest recorded ancestor. `CREW_ROLE` is a second check that must agree. **If any ancestor is a `codex` process (matched by executable path) and it has no record, refuse.** The terminal fallback (the caller is Cramer) applies only when there is a terminal **and no Codex process anywhere in the ancestry**. Start times are compared at the precision the platform gives: `/proc` ticks on Linux, whole seconds from `ps` on macOS. Anything else: refuse | An engineer run calling `integrate`, `push`, `review`, `codex start`; the same with `CREW_ROLE=orchestrator` prefixed; a stale record with a reused pid; an unrecorded `codex` ancestor (the real binary run directly) with a terminal attached; a macOS record whose start time differs only below one second |
| 7 | Reviewer input | `crew review <branch>` takes a branch and nothing else. `crew` writes the reviewer's prompt from a fixed template plus the base and tip SHAs. No text from the lead or the author reaches it; the author's report is not included | A second argument; a branch whose name carries prompt text |
| 8 | Printed text | Anything that came from an agent (deploy check, reports, commit subjects, branch names) is printed with control, escape, bidi-override and zero-width characters removed, and length-capped | The vectors the `agent-row` tests already use |
| 9 | Gate records | A verdict records the reviewer's run id, the tip SHA and the merge-base SHA. `integrate` requires the run record to exist, to be a `reviewer` run that finished, and both SHAs to match what it is about to merge | A hand-made record with no run; a record for another SHA; his branch moved so the merge base differs |

**Point 1 and the launcher's environment refusal (settled at the step-2.1
gate).** The launcher refuses to start with `OPENAI_BASE_URL` or any `CODEX_*`
variable other than `CODEX_HOME` set (6.3). The reviewer's ruling on what that
means for phase 2:

- The supervisor's environment for the `codex` child is the allowlist of point
  1 and holds **no `CODEX_*` name and no `OPENAI_BASE_URL`**. That is how a
  launched role gets past the launcher. The prefix rule is not loosened.
- If one name proves necessary, it is added by name to the launcher's
  `ALLOWED_ENVIRONMENT_NAMES` after it has been confirmed in the pinned
  version's source, through the gate. `CODEX_API_KEY` is the likely one if N1
  settles on API keys for `codex exec`; it is refused today.
- A Codex started from inside a sandboxed Codex shell inherits `CODEX_*` and is
  refused. That is the wanted behaviour, not a defect to fix.

**Point 3, remote pinning, and one conflict with the review.** The review asked
`crew push` to refuse when `pushurl`, `url.*.insteadOf`/`pushInsteadOf`, a
repo-level `credential.helper` or `core.sshCommand` is set **in any scope**.
Finding: this repo's own git config sets
`[url "ssh://git@github.com/"] pushInsteadOf = "https://github.com/"` globally,
on purpose (`private_dot_config/git/readonly_config.tmpl`, with the reason in its
comment). Read literally, the requirement refuses every push on every machine
this repo provisions. The design below meets the intent a different way. **The
reviewer accepted it** with three conditions, which bind steps 2.1 and 3.4 and
are written into the last bullet:

- Global and system config are **not read at all** by `priv_git()` (point 1), so
  no rewrite, helper or ssh command from those scopes can apply.
- Repo and worktree config are checked against an **allowlist of keys**
  (`core.repositoryformatversion`, `core.filemode`, `core.bare`,
  `core.logallrefupdates`, `core.ignorecase`, `core.precomposeunicode`,
  `extensions.worktreeconfig`, `remote.origin.url`, `remote.origin.fetch`,
  `remote.origin.gh-resolved` (written by `gh`), `branch.*.remote`,
  `branch.*.merge`, `branch.*.agent-*`, `user.name`, `user.email`). Any other
  key, including every `url.*`, `pushurl`,
  `credential.*`, `core.sshCommand`, `filter.*`, `include.*`, refuses and names
  the key. The list is extendable in `~/.config/crew/config.toml`.
- `crew` reads `remote.origin.url` and parses it with **one strict anchored
  pattern** that accepts only the three forms `https://github.com/<owner>/<repo>`,
  `ssh://git@github.com/<owner>/<repo>` and `git@github.com:<owner>/<repo>`
  (optional `.git`), with **no userinfo other than `git@` in the ssh forms and
  no port**. Anything else refuses. The owner is compared **exactly,
  case-insensitively**, with the allowed-owners list (N8). `crew` then builds
  `ssh://git@github.com/<owner>/<repo>.git` itself and pushes to that literal
  URL, not to the name `origin`, through the pinned `ssh` with
  **`-o StrictHostKeyChecking=yes`**. The URL is recorded in `pushes.json`.

**Costs of hooks off.** Repos that rely on a pre-commit or pre-push hook lose it
for commits and pushes made through `crew`: secret scanning is replaced by
`gitleaks` at push (3.3, check 6); formatters and linters are not replaced, so
the engineer's brief tells it to run them. Git LFS: `priv_git()` has no LFS
filter, so `crew commit` refuses when a changed path has a `filter` attribute
and `crew push` refuses as in 3.3. A repo that uses LFS for files agents touch
is out of scope for the Codex team in this cut.

### 3.5 Secrets, environment, data at rest

**Environment of every command (R2).** An allowlist. Appendix A has the draft.

- Kept: `HOME`, `PATH`, `USER`, `LOGNAME`, `SHELL`, `LANG`, `LC_*`, `TERM`,
  `TMPDIR`, `TZ`, `XDG_CONFIG_HOME`, `XDG_CACHE_HOME`, `XDG_DATA_HOME`,
  `XDG_STATE_HOME`, `JAVA_HOME`, `CARGO_HOME`, `RUSTUP_HOME`, `GOPATH`. A tool
  that needs another variable gets it added by name.
- Always dropped, listed explicitly so no later include can re-admit them:
  `SSH_AUTH_SOCK`, `GPG_AGENT_INFO`, `DBUS_SESSION_BUS_ADDRESS`, `DOCKER_HOST`,
  `KUBECONFIG`, and (my addition) `XDG_RUNTIME_DIR`, which is the directory those
  sockets live in.
- Excluded by pattern: Codex's defaults (`*KEY*`, `*SECRET*`, `*TOKEN*`) plus
  `*PASSWORD*`, `*PASSWD*`, `*CREDENTIAL*`, `*AUTH*`, `DATABASE_URL`.
- Dropping a variable hides the address, not the socket. Whether the sockets
  themselves are reachable is V19.

**Secret paths: one list.** `.chezmoidata/agent-secrets.yaml` holds every path
and glob, each tagged with the tools it applies to. Codex's three permission
profiles render their `deny` tables from it. The paths, grouped:

- Keys and agents: `~/.ssh`, `~/.gnupg`, `~/.password-store`,
  `~/.local/share/keyrings`, `~/.config/op`, `~/.config/sops`, `~/.vault-token`.
- Cloud and clusters: `~/.aws`, `~/.azure`, `~/.config/gcloud`, all of `~/.kube`,
  `~/.docker/config.json`, `~/.databrickscfg`, `~/.terraformrc`,
  `~/.terraform.d/credentials.tfrc.json`.
- Source hosts and registries: `~/.config/gh`, `~/.git-credentials`,
  `~/.config/git/credentials`, `~/.netrc`, `~/.npmrc`, `~/.pypirc`,
  `~/.cargo/credentials.toml`, `~/.m2/settings.xml`, `~/.sbt/.credentials`,
  `~/.ivy2/.credentials`, `~/.gradle/gradle.properties`.
- The agents' own state: `~/.codex/auth.json`, `~/.codex/sessions`,
  `~/.codex/history.jsonl`, `~/.claude/.credentials.json`, `~/.claude.json`,
  `~/.claude/projects`, `~/.config/chezmoi`.
- Browser profiles: `~/.mozilla`, `~/snap/firefox`, `~/.config/google-chrome`,
  `~/.config/chromium`, `~/.config/BraveSoftware`, and on macOS
  `~/Library/Application Support/{Google/Chrome,Firefox,BraveSoftware}`,
  `~/Library/Safari`, `~/Library/Cookies`, `~/Library/Keychains`.
- Inside any workspace: `**/.env`, `**/.env.*`, `**/*.pem`, `**/*.key`,
  `**/id_rsa*`, `**/id_ed25519*`, `**/.mise.local.toml`, `**/*mise*.local.toml`.

**Parity, both directions** (`tests/agent-secrets-test.py`): every entry tagged
for a tool appears in that tool's rendered config, and every secret-path deny in
either tool's config comes from the list. On the Claude side there is also a
floor: `tests/golden/claude/settings-deny-floor.json` is **the whole shipped
deny list, and the test requires equality**, so no deny of any kind is added
or dropped without the golden file changing in the same commit. Two things
are not as the review of revision 2 phrased them:

- **The list cannot be identical for both tools.** Claude agents are told to
  read their own transcripts under `~/.claude/projects` after a context
  compaction; denying that path to Claude breaks its recovery. So entries carry
  a `tools:` tag, and `~/.claude/projects` is Codex-only. Everything else
  defaults to both.
- **`settings.json` is a template that renders the `Read(...)` denies from the
  list.** Revision 3 kept it a hand-edited file tied to the list by a test and
  named rendering as the alternative; step 1.3 took the alternative. The file
  is `dot_claude/settings.json.tmpl`, and the denies come through the partial
  `.chezmoitemplates/agent-secrets/claude-read-denies`. The Claude `Read(...)`
  deny list goes from 15 entries to 59, a permissions change that goes through
  the gate with step 1.3. **All entries, the macOS ones included, render on
  every OS**: the partial is given the list and nothing else, so its output
  does not vary by machine.

**From one entry to each tool's spelling (new in revision 4, for step 1.3).**
The two tools spell a deny differently, so the list says what each entry
becomes and the test derives the expected strings the same way:

| Entry | Codex (`[permissions.<p>.filesystem]`) | Claude (`permissions.deny`) |
|---|---|---|
| `{ path: "~/.netrc" }`, a file | `"~/.netrc" = "deny"` | `Read(~/.netrc)` |
| `{ path: "~/.ssh", dir: true }`, a tree | `"~/.ssh" = "deny"` | `Read(~/.ssh/**)` |
| `{ glob: "**/.env" }`, in a workspace | `"**/.env" = "deny"` under `":workspace_roots"` | `Read(**/.env)` |
| any entry with `claude: ["Read(...)", ...]` | as above | the derived string **and** each listed one |

`claude:` exists for the spellings `settings.json` already has that do not
derive from a path (`Read(./.env)`, `Read(**/.ssh/**)`, the three `//**/`
mise forms). The second direction of the test accepts a `Read(...)` deny only
when it derives from an entry or is listed in one. `tools:` narrows an entry to
one tool, as above. The test accepts a `claude:` value only in the shape
`Read(...)`, so the field cannot carry any other kind of permission entry
(review, recommended).

**What Claude's matcher does with these, by evidence (from step 1.3):**

- A deny ending in `/**` covers the directory itself in Claude Code 2.1.337
  (code read, not probed), so the derivation does not add the bare path.
- Paths with spaces, which the macOS `Application Support` entries have, are
  unprobed.
- Both are probes to repeat on a Claude Code version bump.
- A `Read` deny also blocks Edit and Write on the path, and reaches `cat`,
  `head`, `tail` and `sed` in Bash, but not a subprocess that opens the file
  itself (docs: [S29] as fetched on 2026-12-06, which describes the current
  Claude Code and not 2.1.337; not probed). The same page lists two more
  things a `Read` deny does not stop: NotebookEdit, and a command that reads
  files without naming them, such as `grep -r` run from the directory that
  holds the file.
- **The workspace globs are scoped to the session's directory tree on the
  Claude side.** A rule without a `//`, `~/` or `/` prefix is (docs, and the
  reviewer's reading of 2.1.337). That is existing behaviour, not something
  step 1.3 changed: `Read(**/*.pem)` does not cover a `.pem` outside the tree
  the session started in. **Follow-up before step 1.5, through the gate:** add
  `//**/` spellings through `claude:`. `*.pem` and `*.key` are denied
  filesystem-wide too: decided by Cramer by default on 2026-12-06 (N16), with
  `*.pem` to be backed off if it proves noisy. The follow-up is being built
  on `agent/craft-engineer/rooted-secret-globs-2`.
- **Future work, recorded and not designed here (from the Claude-side
  review, as passed to me on 2026-12-06): a list of paths agents may not
  write.** The secrets list is about reading. The review's reason for a
  second list, of `Edit(...)` denies, with `~/.ssh/**` first: "a Read deny
  does not cover Bash redirects or NotebookEdit". Also to be evaluated
  there: `permissions.blockWritesOutsideWorkingDirectories`. One thing to
  settle when it is designed, which I leave open: the page I fetched says
  a `Read` deny blocks Edit and Write on the path and, in a Bash command
  Claude Code can analyse, redirection targets as well ([S29]; the current
  docs, not probed), and agrees that NotebookEdit is not covered. That and
  the review's sentence do not say the same thing about redirects. Whoever
  designs the list probes it on the pinned Claude Code first.

**On the Codex side two things are not established**, and step 1.4 verifies
both instead of assuming them (V29): that a filesystem key may be rooted at
`~` at all, since the config reference documents "an absolute path or special
token" [S1]; and whether a glob deny can be rooted there, since the globs
apply under `:workspace_roots` only and today a `.env` outside a workspace is
readable (review, recommended). The first is answered yes from the source by
the review of step 1.4, not yet run; and that review adds that a pattern
entry denies reading only, so a profile that can write may be able to
rename a denied file and read it (7.2; V35, V36).

**Data at rest and egress.**

- `history.persistence = "none"`.
- Session files under `~/.codex/sessions` cannot be turned off while
  `crew codex resume` exists (resume reads them). They are denied to every
  sandbox and pruned with the run records.
- `<main>/.git/crew/runs/<run>/` keeps the brief copy, the final report and the
  status. The event stream (`--json`), which contains everything the agent read,
  is **not kept** unless `CREW_KEEP_EVENTS=1`. `crew codex prune` deletes
  finished runs and session files older than 14 days; the supervisor calls it at
  each start. Gate records and `pushes.json` are kept: they are the audit trail.
- Credential store: `keyring` on macOS and on a Linux machine where chezmoi data
  says one exists (V10); `file` elsewhere. Never `auto`, which hides which one
  was used. A keyring is the better store only if the sandbox cannot reach it:
  a file is covered by a `deny` entry; a keyring reachable over the session bus
  is covered by nothing. **V19 settles this per platform before any regulated
  use**: if the bus is reachable from the sandbox, the value is `file` there.
  The config test asserts the rendered value on each platform and fails on
  `auto`.
- `web_search = "disabled"` (N7). Every repo is regulated unless marked, a
  per-repo switch would need trusted project config (3.6), and a query can carry
  what the agent just read. V22 decides whether `"cached"` is acceptable later.
- Analytics, feedback uploads and memories off. Cloud tasks are not used.
- No secrets or PHI belong in a brief; the brief is copied into `.git/crew/`.

### 3.6 Project config and trust (R5)

A trusted project's `.codex/config.toml` loads above the profile and can set
`sandbox_mode`, which drops every deny entry [S2][S9].

- **Self-test: FAIL**, not a notice, when any project marked trusted in
  `~/.codex/config.toml` contains `.codex/`.
- **Launcher:** refuses to start in a directory whose project root is trusted
  and has `.codex/`. This catches a `.codex/` that arrived by `git pull` after
  the last self-test. As built it takes the wide reading until V7 says how
  trust is keyed (6.3).
- **`crew codex start`, `resume`, `review`:** never add a trust entry, and refuse
  a workspace that contains `.codex/` at all. V7 must show that an untrusted
  directory's project config, rules and hooks do not load, and whether trust is
  keyed by path or by repository (a workspace of a trusted repository may
  inherit it).
- **`crew integrate`** treats a branch that changes anything under `.codex/`,
  `.agents/`, `.husky/`, or `.pre-commit-config.yaml`, `.gitattributes`,
  `.gitmodules` as touching a gate trigger, mechanically: no waiver is accepted
  for it in any repo (5.4).
- V20 asks whether a sandboxed process can create `.codex/`, `.husky/` or a
  nested `.git` in its workspace. If it can, `crew commit` refuses to commit
  those paths, which it does anyway for `.codex/`.

### 3.7 What enforces each written rule

"Sandbox" is OS-enforced. "crew" is our code. "Prompt" means Cramer answers.
"Rule" is a speed bump. "Written" is instructions only.

| Rule (source) | Codex enforcement | Claude today |
|---|---|---|
| Never merge a PR | Rule; no network, so prompt | deny list (spellings) |
| Push only as `cramer/<name>`, never base, never force | crew, behind a prompt; raw pushes: rule, then no network | deny list (spellings), written |
| PR needs his yes | Prompt | written |
| His checkout is read-only | **Sandbox** for the lead, the engineer and the reviewer. `.git` is read-only everywhere and no rule lets a raw git command out | written |
| Commits carry no hooks' side effects and no AI attribution | crew makes them | written |
| Never delete an agent workspace or branch | Sandbox + rule; `crew clean` refuses without a terminal | deny list, written |
| `terraform destroy`, `kubectl delete ns`, `helm uninstall` | Rule; no network, so prompt | deny list (spellings) |
| Database drops, KMS deletion, disabling backups or audit logs | No network, so prompt | written |
| Bulk `rm -rf` | Sandbox confines it to the workspace | allowed, written |
| Prod-context commands need his confirmation | No network, so **every** remote command prompts | written |
| Nothing applied to prod or fleet by an agent | Prompt; a headless role cannot be approved at all | ask list, written |
| No secret reads | **Sandbox** `deny` (beta); environment allowlist | `Read(...)` deny; written for shell |
| No secrets in what is pushed | `gitleaks` in `crew push` | hooks where a repo has them |
| No secrets or PHI in code, commits, logs | Written | written |
| No host modification | Sandbox; `sudo` prompts | ask on `sudo`, written |
| Do not edit the agent rules | Sandbox | deny list |
| Do not work around the controls | Written | written |

### 3.8 Cross-tool exposure

Claude-side agents are not sandboxed. One of them could rewrite
`~/.claude/bin/crew`, forge `<main>/.git/crew/gate/<sha>.json`, edit the
launcher, or change `~/.codex/*.toml`. Designed in:

- `Edit(//**/.git/crew/**)` and `Edit(**/.git/crew/**)` join the Claude deny
  list (the existing `Edit(~/.claude/**)` entries already cover `crew`
  itself). Both are needed: a rule without a `//`, `~/` or `/` prefix is
  scoped to the session's directory tree, so the `**/` form alone does not
  protect the main checkout's records from an agent in a sibling worktree
  (docs, and the reviewer's reading of Claude Code 2.1.337).
- `crew` is deployed `readonly_` (`dot_claude/bin/readonly_executable_crew`), as
  are the launcher and `~/.config/crew/*`.
- Both self-tests run `chezmoi verify` on `~/.claude/bin/crew`,
  `~/.local/bin/codex`, `~/.config/crew` and the managed `~/.codex` files, and
  fail on a difference.

**Residual risk, honestly:** these stop the Edit tool and catch drift at the next
`chezmoi apply`. They do not stop a Claude agent's Bash, which can `chmod` and
write any of those files, or write a gate record directly. Nothing in user space
can: such an agent can read and write whatever Cramer can. The Codex gate is
therefore as trustworthy as the least constrained agent that has run in the same
repository since the last verify. Closing it needs either a sandbox on the
Claude side or records kept somewhere agents cannot reach, and neither is
proposed here.

### 3.9 Limits to know before trusting it

- **Approval fatigue.** "Always allow" in the TUI appends to
  `~/.codex/rules/default.rules`, which chezmoi does not manage. That is how an
  `allow` on `git commit` could come back. The launcher refuses to start while
  that file holds an `allow` whose first token is `git`, `gh`, `crew`, an
  interpreter, a build tool or a command that runs another, or a rule it cannot
  read, and names the line (6.3). That check lets an `allow` on `curl`, `cat`
  or `ssh` through (ran), and those run unsandboxed too. So the self-test
  fails on **any** `allow` in that file while phase 1 has none of its own
  (7.3, check 16; C7), and from step 1.5 the launcher refuses to start on one
  too (N14, decided 2026-12-06).
- **Phase-1 commits run hooks.** Until `crew commit-here` exists (step 2.4), a
  `git commit` that Cramer approves for `solo` runs outside the sandbox, and so
  do the workspace's hooks, which the agent could have written or repointed.
  That is the same exposure as the Claude side. Before approving, check
  `git status` for changes to hook paths (`.husky/`, `.pre-commit-config.yaml`,
  `.githooks/`, anything `core.hooksPath` names).
- **If it breaks:** an unenforceable profile is refused, not ignored [S9]. What
  Codex does when the Linux sandbox cannot start is documented only as "a
  startup warning" [S10]; V6, and the self-test fails loudly on it.
- **`codex exec` and profiles (V13).** The docs say exec defaults to a read-only
  sandbox [S24]. V13 must show three things under `codex exec --profile
  engineer`: a workspace write succeeds, a denied read fails, an outbound
  connection fails. **If it does not, nothing is adopted automatically**: the
  options (`-c default_permissions=...`, or legacy `workspace-write` without
  deny entries) change the posture and return to design and review.
- **The launcher is not a boundary** (6.3).

### 3.10 Options weighed for the sandbox (unchanged)

| Option | For | Against |
|---|---|---|
| **A. Permission profiles with `deny` (chosen)** | The only mechanical "no secret reads"; three variants share one deny list | Beta; one stray `sandbox_mode` disables it |
| B. Legacy `sandbox_mode` | Stable | Reads unrestricted |
| C. B plus `/etc/codex/requirements.toml` | User config cannot relax it | `sudo`; deferred (D8) |

Rejected: a `PreToolUse` guard hook, the mechanism retired from the Claude side
on 2026-10-20 (3dcda2f); Codex also skips a changed hook until re-trusted.

## 4. Single source of truth (decided: shared partials)

- **Rules.** `.chezmoitemplates/agent-rules/{restrictions,hard-rules,conventions,formatting}.md`
  hold the section bodies, called with `(dict "harness" "claude")` or `"codex"`.
  `dot_claude/CLAUDE.md.tmpl` = today's intro + today's **Git** section + the
  partials. `private_dot_codex/AGENTS.md.tmpl` = a Codex intro + a Codex **Git**
  section + the same partials. **Step 1.1: built, on `main`**, held to
  `tests/golden/claude/CLAUDE.md.golden` by `tests/agent-rules-test.py`. The
  Codex template is step 1.4.
- **Roles.** Only the four roles both tools have are templated:

  | Partial | Claude file | Codex |
  |---|---|---|
  | `agent-roles/craft-engineer.md` | `agents/craft-engineer.md` | `engineer.config.toml` |
  | `agent-roles/security-reviewer.md` | `agents/security-reviewer.md` | `reviewer.config.toml` |
  | `agent-roles/solo.md` | `agents/solo.md` | `solo.config.toml` |
  | `agent-roles/orchestrator/*.md` | `agents/orchestrator.md` | base `config.toml` |

  `spike-engineer`, `system-designer` and `incident-responder` stay plain Claude
  files. The partials take `(dict "harness" ... "role" ...)`, so the hand-off
  block names `agent/engineer/<task>` under Codex and `agent/craft-engineer/<task>`
  under Claude.
- **The engineer's reference files.** The Claude team has one engineer,
  `craft-engineer`, which loads `~/.claude/reference/infrastructure.md` or
  `hardware.md` when the brief names the domain (on `main`:
  `dot_claude/reference/{infrastructure,hardware}.md`; the former
  infrastructure and hardware specialists are gone). Codex uses the same two source
  files: `private_dot_codex/reference/<name>.md.tmpl` is one line,
  `{{ include "dot_claude/reference/<name>.md" }}`, and the role partial names
  `~/.codex/reference/` when the harness is Codex.
- **The orchestrator is split by heading.** Shared: *The team*, *Routing*, *The
  security gate*, *Reporting back*. Per tool: *Working with the team* (Claude:
  `git merge`, `git push`, `gh pr create`; Codex: the `crew` verbs) and *Small
  changes* (Claude only). The team and routing sections branch on the harness,
  since Codex has two launched roles and Claude has five specialists.
- **Done means byte-identical:** every rendered Claude file equals the file at
  the commit before the change. The Claude team merge has landed, so the
  baseline for the role steps is the text on `main`.

Options rejected: slicing `CLAUDE.md` by heading from the Codex template; one
file for both tools; a generator script; two copies and a drift test.

**The command deny list is not shared.** Claude's is globs over a command
string; Codex's is argv prefixes over a default that already blocks the network.
One table of sample commands with the required outcome drives the Codex checks
(appendix B). Secret paths are shared (3.5).

## 5. The team under Codex

### 5.1 Four roles, and what covers the rest

| Role | Codex | Launch | Sandbox | Works in |
|---|---|---|---|---|
| **lead** (orchestrator) | plain `codex` | Cramer | `envious-lead` | his checkout, read-only |
| **engineer** | profile `engineer` | `crew codex start engineer <task>` | `envious-write` | `<repo>.engineer.<task>` on `agent/engineer/<task>` |
| **reviewer** (security-reviewer) | profile `reviewer` | `crew review <branch>` | `envious-read` | the workspace under review, read-only |
| **solo** | `codex -p solo` | Cramer | `envious-write` | the directory he starts it in |

The role ids are `engineer` and `reviewer`, so a branch name shows which tool
made it (`agent/engineer/...` is Codex, `agent/craft-engineer/...` is Claude).
The lead's id stays `orchestrator`, because both tools share the
`<repo>.orchestrator` integration workspace.

| Claude role or domain with no Codex role of its own | Covered by |
|---|---|
| `craft-engineer`'s infrastructure and hardware domains (on the Claude side one role now, not a specialist each) | The **engineer**, with `Domain: infrastructure` or `Domain: hardware` in the brief and the reference file (section 4). Headless, it has no network: it can write and statically check Terraform, units, udev rules and scripts, and cannot `terraform init`, plan against real state, reach a cluster or a device. For that, **use the Claude team**, or Cramer runs `crew codex engineer <task>` interactively and approves each networked command |
| spike-engineer | **solo** in his checkout, driven by Cramer. The lead does not launch throwaway work |
| system-designer | **Use the Claude team** for a design that needs options and ADRs. A short design note is an engineer task |
| incident-responder | **Use the Claude team.** A read-only Codex role with no network asks before every remote read, which is right for prod and too slow for an incident |

**Adding a role later** takes: a role partial (or an existing Claude one); a
`private_dot_codex/<role>.config.toml.tmpl` naming one of the two permission
profiles; one row in `crew`'s role table (id, permission profile, own workspace
or not); a line in the orchestrator's routing partial; rows in the tests. No new
rule and no new permission profile. The exception is a role that writes **in his
checkout** (a Codex spike-engineer): that is a third launch mode and needs its
own review.

### 5.2 The mechanism, and the options

| Option | What it is | Verdict |
|---|---|---|
| **M1. Processes through `crew` (chosen)** | Each launched role is a headless `codex exec` in its own directory under its own profile | Keeps workspace isolation, the read-only reviewer and the gate mechanically. Costs live approvals inside the role |
| M2. Native subagents | `~/.codex/agents/<role>.toml` | They share the lead's directory and sandbox: with a read-only lead they cannot write; with a writable lead they write in his checkout |
| M3. Mix | M1 for the roles; native subagents only for read-only exploration inside the lead | **What the design does** |
| M4. `crew` as an MCP server | The same verbs as MCP tools | Structured arguments, but a protocol server to maintain. In reserve if rule matching proves flaky (V14) |

### 5.3 A task, end to end

1. Cramer runs `codex` in his checkout. The launcher records the session; the
   base config makes it the lead.
2. The lead writes a brief to `~/.local/state/crew/briefs/<repo>/<task>.md` (the
   one place it can write), naming the domain if there is one, and runs
   `crew codex start engineer <task> --brief <file>`.
3. `crew` creates `<repo>.engineer.<task>` on `agent/engineer/<task>` from the
   checkout's HEAD and starts a detached supervisor. The supervisor runs
   `codex exec --profile engineer --cd <workspace> -o <report>` through the
   launcher with the brief on stdin. The engineer checkpoints with
   `crew commit "<message>"`. When it exits the supervisor commits leftovers as
   `[engineer] <task>` and writes the status and the branch block.
4. The lead runs `crew codex wait`, reads the report and `crew diff engineer`.
5. `crew review agent/engineer/<task>`: a reviewer process under `envious-read`,
   in that workspace, with a prompt `crew` wrote, returns a schema-checked
   verdict that `crew` records against the tip and merge-base SHAs.
6. `crew integrate <task> <branch>...` merges `--no-ff` in `<repo>.orchestrator`.
   `crew push <name>` and `crew pr <name>` each stop at Cramer's prompt.
7. The lead reports once: what changed, the verdict, the branch block, the PR.

### 5.4 The `crew` verbs

`crew` stays at `~/.claude/bin/crew`. Rules name that absolute path. Every verb
with a rule follows 3.4.

| Verb | Rule | Who | Contract |
|---|---|---|---|
| `crew codex start <role> <task> --brief <file>` | allow | lead | `engineer` only (the reviewer is started by `crew review`). New workspace and branch, base recorded. Refuses a workspace containing `.codex/`, and more than `CREW_MAX_RUNS` (default 4) running. Prints run id `<role>.<task>`, path, branch |
| `crew codex resume <run> --brief <file>` | allow | lead | `codex exec resume` in the same workspace: the follow-up path, since a run cannot be steered |
| `crew commit "<message>"` | allow | engineer | One argument: the message, at most 2000 characters, control characters removed, passed on stdin. Stages everything in the run's workspace (the path from the run record) except paths on the secret list, `.codex/`, and paths with a `filter` attribute, which refuse. Hooks off. Refuses any role but a recorded engineer run |
| `crew commit-here "<message>"` | **prompt** | solo | The same commit in solo's launch directory, where the tree may hold Cramer's own changes, so he sees and approves each one |
| `crew fetch` | allow | lead | No arguments. Fetches `+refs/heads/*:refs/remotes/origin/*` from the pinned URL, no tags, no submodules, hooks off |
| `crew review <branch>` | allow | lead | 3.4 points 7 and 9. The branch must have a workspace. Refuses while a run is active in it, or if its HEAD is not the branch tip or the tree is dirty. Verdicts: `APPROVE`, `APPROVE WITH CHANGES`, `BLOCK` |
| `crew integrate <task> <branch>...` | allow | lead | Refuses unless `<repo>.orchestrator` is clean and at his branch tip. **In a regulated repo every branch needs an `APPROVE` for its tip; there is no waiver** (N4). In a repo `crew regulated` finds marked, `--no-gate <branch>=<reason>` is accepted and recorded, except for a branch that changes the marker or a path in 3.6. Merges `--no-ff`, hooks off, aborts on conflict, checks `HEAD^2` equals the reviewed SHA |
| `crew push <name> --deploy-check <text>` | **prompt** | lead | 3.3 |
| `crew pr <name> [--base <b>]` | **prompt** | lead | `gh pr create` for a branch `crew` pushed |
| `crew codex wait`, `status`; `crew regulated`; `crew list / path / diff` | none | anyone | Read-only; run inside the sandbox |
| `crew codex <role> [task]` | none | Cramer, at a terminal | The interactive form: the same workspace, a TUI session he can approve things in. Refuses without a terminal or under a recorded session |
| `crew codex prune` | none | Cramer, the supervisor | 3.5 |
| `crew clean` | forbidden | Cramer | Unchanged; refuses without a terminal |

**Built on 55de4e8** (the `crew` fix, on `main`):

- `mark_active` / `last_active`: `crew codex start` and the supervisor call
  `mark_active` at launch and at stop, so `crew path` and `crew diff` order
  Codex and Claude workspaces by the same clock.
- The rule that `hook-stop` acts only in a workspace it can vouch for is the
  same rule as 3.4 point 2, taken further: the supervisor never looks at a
  working directory at all, only at the path in its run record.
- `crew codex start` labels its branch with `branch.<b>.agent-launch` set to the
  run id, so a Claude agent that stops inside a Codex workspace is not vouched
  for and `hook-stop` leaves it alone.
- `adopt_branch` is gone; nothing here used it.

Workspace creation is taken out of `create_workspace` into one function both the
hook and `crew codex` call. The Codex path calls it through `priv_git()`; the
Claude hook path is unchanged.

### 5.5 State, and who can write it

| Path | Holds | Writable by |
|---|---|---|
| `~/.local/state/crew/briefs/<repo>/` | Briefs the lead writes | the lead's sandbox only |
| `~/.local/state/codex-launch/` | Probe passes (`probes/`) and the binary-hash cache, both built; checks that held or failed (`held/`, step 1.5); the installer's own state (`install.json`) and its append-only log of every release verified and every switch (`installs.jsonl`, step 1.7; never pruned; 6.2); session records from step 2.1 (6.3) | the launcher, the checker and the installer; no sandbox |
| `~/.local/share/codex/` (Linux) | Each install in `<version>-<sha12>/`, the `current` link, and from step 1.7 the pinned `cosign` in `tools/` | the installer only; no sandbox. **"No sandbox" was not true as step 1.4 built it** (review of revision 5, A5): this path was missing from the `read` extras of `envious-write`, so with the home directory as the workspace a sandboxed `solo` could write here. `current` is a link; repointing it to a kept older install that still has a probe record would start that version with no installer, no check and no message (the reviewer's reading, inferred). The path joins the extras (appendix A); V38 runs it |
| `<main>/.git/crew/runs/<run>/` | Brief copy, report, status, pid record | `crew` only: `.git` is read-only in every sandbox |
| `<main>/.git/crew/gate/<sha>.json` | Verdicts | `crew` only |
| `<main>/.git/crew/pushes.json` | What `crew` pushed, where, for which task | `crew` only |

"`crew` only" holds against every Codex role. It does not hold against a
Claude-side agent (3.8).

### 5.6 Each invariant: enforced or written

| Invariant | Under Codex | Enforced by |
|---|---|---|
| The lead routes and does not do the engineer's work | The lead cannot write files or commit | **Sandbox + crew** (written if D4 goes the other way) |
| The engineer: own workspace, own branch, cut from his current branch, new per launch | `crew codex start` | **crew** |
| The engineer never touches his checkout | Workspace is the only writable root; `crew commit` acts only in the recorded workspace | **Sandbox + crew** |
| The reviewer is read-only | `envious-read`; no verb accepts the reviewer role | **Sandbox + crew** |
| The reviewer is not the author and is not briefed by the lead | A separate process; prompt written by `crew` | **crew** |
| Gate before integration | Regulated: every branch. Marked not regulated: verdict or recorded waiver, no waiver on the mechanical triggers | **crew**; in a marked repo "does a trigger apply" is partly **written** |
| A marker change always goes through the gate | `crew integrate` computes it | **crew** |
| No integration on `BLOCK` or `APPROVE WITH CHANGES` | Refused | **crew** |
| What is merged is what was reviewed | Verdict keyed by tip and merge-base SHA, tied to a reviewer run; `HEAD^2` check | **crew** |
| Integration branch holds merge commits only, `--no-ff` | `crew integrate`; `crew push` re-checks | **crew** |
| Only the lead integrates and pushes | Role from the process tree and `CREW_ROLE`; no other path has the network | **crew + sandbox** |
| Push only to `origin`, only `cramer/<name>`, never the base, never force | Refspec and URL built by `crew`, behind a prompt | **crew + prompt** |
| Deploy exception | CI-definition changes hold the push | **crew** for that half; **written** for judging the triggers |
| A PR needs his yes each time | `prompt` rule on `crew pr` | **Prompt** |
| Never merge a PR | No verb; rule; no network | **Sandbox + prompt** |
| Agent branches stay local | Only the integration branch is ever pushed | **crew** |
| Never merge main into an agent branch | A merge writes `.git`, so it prompts | **Prompt**; the rule itself is written |
| Never delete a workspace or `agent/` branch | Sandbox, rule, `crew clean` at a terminal only | **Sandbox** |
| Hand-off ends with the branch block; leftovers are committed | Supervisor | **crew** |
| Routing, one consolidated summary, verify or attribute claims | Orchestrator text | **Written** |
| No secrets, no PHI in what is written | `gitleaks` at push for secret shapes; otherwise text | **crew** in part; **written** |

### 5.7 What he loses relative to the Claude team

1. **Nothing can be approved inside a launched role**, so no network there: no
   dependency install, no `terraform plan`, no `kubectl`, no `ssh`. With one
   generalist this is the main limit on infrastructure and hardware work (5.1).
2. **Three roles' specialised instructions.** Spike, design and incident work go
   to the Claude team or to solo.
3. **The lead's small changes.** Every change is an engineer launch.
4. **No live view and no steering.** `crew codex status`; a follow-up is
   `crew codex resume`, after the run ends.
5. **Advance PR approval** becomes a keypress; so does every push until he flips
   N2.
6. **Hooks.** Commits and pushes through `crew` run no repo hooks (3.4).
7. **Web search** (N7), **agent memory**, and **`solo` pushing**.
8. **LFS repositories** for files agents touch (3.4).

**Truly impossible today:** a role that is both isolated and able to ask Cramer
something mid-run. The closest substitute is `crew codex engineer <task>`
interactively, which he drives himself.

### 5.8 If D4 goes the other way

If plain `codex` gets `envious-write` in his checkout instead of `envious-lead`:
the lead can edit files there, so "the lead does not do the engineer's work" and
"none is made in my checkout" become written rules. It still cannot commit:
`crew commit` refuses the lead. Nothing else changes.

## 6. Layout and packaging

### 6.1 Files

| Source | Deployed | Step |
|---|---|---|
| `.chezmoitemplates/agent-rules/*.md`, `dot_claude/CLAUDE.md.tmpl` | `~/.claude/CLAUDE.md`, unchanged | 1.1, on `main` |
| `.chezmoidata/agent-secrets.yaml`; `.chezmoitemplates/agent-secrets/claude-read-denies`; `dot_claude/settings.json.tmpl` (was `settings.json`); `tests/agent-secrets-test.py`; `tests/golden/claude/settings-deny-floor.json` | `~/.claude/settings.json`, with the `Read(...)` denies rendered from the list | 1.3 |
| `.chezmoidata/packages.yaml`: `packages.codex`, `packages.cosign`, `bubblewrap` in the apt list | (data) | 1.2, built |
| `.chezmoiscripts/run_after_install-codex.py.tmpl` (Python) | Linux: `~/.local/share/codex/<version>-<sha12>/` and the `current` link | 1.2, built |
| `dot_local/bin/readonly_executable_codex.tmpl` (Python) | `~/.local/bin/codex`, the launcher | 1.2, built |
| `private_dot_codex/AGENTS.md.tmpl` | `~/.codex/AGENTS.md` | 1.4 |
| `.chezmoitemplates/codex/config.toml`, `private_dot_codex/modify_private_config.toml` | `~/.codex/config.toml` | 1.4 |
| `private_dot_codex/solo.config.toml.tmpl` | `~/.codex/solo.config.toml` | 1.4 |
| `private_dot_codex/rules/envious.rules.tmpl` | `~/.codex/rules/envious.rules` | 1.4 |
| `private_dot_codex/app-server-daemon/settings.json` | `~/.codex/app-server-daemon/settings.json`: the background server's updater and remote control, both off (7.2, item 3a) | 1.4 |
| `dot_local/bin/readonly_executable_codex-selftest.tmpl` (Python) | `~/.local/bin/codex-selftest`, the checker: the self-test as a deployed file, so that the installer can run it on a binary before switching to it (7.3) | 1.5 |
| `.chezmoiscripts/run_after_selftest-codex.py.tmpl` | (runs on every apply, after the installer; the name is what orders it, 7.3; it runs the checker and holds no checks of its own) | 1.5 |
| `.chezmoiscripts/run_after_install-codex.py.tmpl`, `.chezmoidata/packages.yaml` again: `latest` mode, the installer's own `cosign`, the pre-switch check | Linux: as above, plus `~/.local/share/codex/tools/cosign-<version>-<sha12>` | 1.7 |
| `tests/codex-config-test.py`, `tests/agent-rules-test.py`, `tests/agent-command-intents.tsv`, `tests/codex-install-test.py` | (repo only) | 1 |
| `dot_claude/bin/readonly_executable_crew` (renamed) | `~/.claude/bin/crew` | 2.1 |
| `private_dot_config/crew/readonly_config.toml.tmpl`, `readonly_gitconfig.tmpl` | `~/.config/crew/` | 2.1 |
| `tests/crew-priv-test.py`, `tests/crew-codex-test.py`, `tests/crew-push-test.py` | (repo only) | 2, 3 |
| `.chezmoitemplates/agent-roles/*`, `dot_claude/agents/{craft-engineer,security-reviewer,solo,orchestrator}.md.tmpl` | `~/.claude/agents/*.md`, unchanged | 2.2, 3.1 |
| `private_dot_codex/{engineer,reviewer}.config.toml.tmpl`, `private_dot_codex/reference/*.md.tmpl` | `~/.codex/` | 2.3 |
| `dot_agents/skills/crew/SKILL.md` | `~/.agents/skills/crew/SKILL.md` | 4 |

- **`config.toml` is written by Codex too** (trust entries). The target is a
  chezmoi modify template [S23]: render the managed partial, copy each
  `[projects]` entry's `trust_level` and nothing else (7.2)
  from the existing file, write the result. Managed keys always win. Checked on
  chezmoi 2.74.1.
- **Rollback:** revert the merge and add `.codex/AGENTS.md`, `.codex/config.toml`,
  `.codex/*.config.toml`, `.codex/rules/envious.rules`, `.codex/reference`,
  `.config/crew`, `.local/bin/codex` to `.chezmoiremove`. `crew`'s new verbs are
  inert without the rules. On Linux, remove `~/.local/share/codex`; on both,
  `~/.local/state/codex-launch`. With `.local/bin/codex` gone, macOS is back on
  the cask's binary directly.

### 6.2 Installing Codex on Linux (D7, R3)

**What a SHA-256 proves.** The digest in GitHub's release metadata and the
archive come from the same origin, so a match proves the download was not
corrupted and nothing about who built it. Authenticity needs the signature.

**What is known about signing.** The Linux package archive
`codex-package-<triple>.tar.gz` and the Linux binaries are signed in
`.github/workflows/rust-release.yml`, which runs on tags `rust-v*.*.*`, through
a composite action that calls
`cosign sign-blob --new-bundle-format=false --use-signing-config=false --bundle <asset>.sigstore`
with cosign v3.1.4 (source, verbatim: the action at `rust-v0.174.0`, identical
on `main`) [S26][S28]. For a keyless GitHub Actions signature that implies:

```
issuer    https://token.actions.githubusercontent.com
identity  https://github.com/openai/codex/.github/workflows/rust-release.yml@refs/tags/rust-v<version>
```

**The identity is now observed in two real bundles, and still not verified.**
OpenAI publishes no verification instructions. On 2026-12-06 I fetched
`codex-package-x86_64-unknown-linux-musl.tar.gz.sigstore` for 0.172.0 and for
0.174.0 and printed their fields [S33] (observed; no signature, chain or
timestamp was checked, and no `cosign` was run):

- Each is 8,509 bytes in cosign's old bundle format: `base64Signature`,
  `cert`, and `rekorBundle` with `SignedEntryTimestamp` and a `Payload` of
  `body`, `integratedTime`, `logIndex` and `logID`.
- The certificate's subject alternative name is the identity above with the
  release's own tag, and its issuer extension is the issuer above. It also
  carries the repository (`openai/codex`), the ref, the commit, and the
  trigger (`push`). It is valid for ten minutes from the signing.
- The hash logged in the 0.172.0 bundle is the SHA-256 step 1.2 pinned for
  amd64.
- `integratedTime`, the time the transparency log recorded the signature, is
  58 minutes before the release's `published_at` for 0.172.0 and 84 minutes
  before it for 0.174.0.

What remains of V16 is the verification itself: that the pinned `cosign`
accepts such a bundle with these values and rejects an altered one (V30).

**Two modes, set in `packages.codex.mode`.** `latest` is the default from
step 1.7. Until then only `hold` exists, as step 1.2 built it.

| | `latest` (his D7 answer; the default from step 1.7) | `hold` (the only mode built today; a pin from step 1.7) |
|---|---|---|
| Version | The newest stable release that is at least `min_age_days` (7) old, has not been withdrawn or replaced by a patch release, and is newer than what is installed | Exactly `packages.codex.version` |
| Authenticity | The installer's own `cosign verify-blob` on the archive against its `.sigstore` bundle, on every install: issuer pinned, identity pinned to the tag being installed. **Mandatory. Any failure, a missing bundle or a missing `cosign` refuses the release** | Today: his `cosign verify-blob` by hand, recorded as `verified_sha256`. From step 1.7: the same automatic check as `latest` |
| The switch of `current` | After the pre-switch check has passed on the new binary (7.3) | Today: before any probe, as built. From step 1.7: as `latest` |
| What a person does | Vouches once for the `cosign` pin and the signer's identity. Rules on what a release adds, when the check holds it (7.4) | The same, and chooses the version |

Pinning the identity to the exact tag means an older signed archive served under
a newer release name fails.

**Is `hold` kept, and is hand verification? `hold` yes, hand verification of
Codex no.** A pin is still needed: to go back to an earlier version when a
new one misbehaves in a way no check sees, and to stay put on purpose.
`latest` never goes backwards on anything the network says, and only off a
version named in `skip` (below), so without `hold` there is no way to choose
a version and stay on it. Verifying each version by hand is not kept, because
after step 1.7 it would be a second way to decide that an archive is
authentic, with its own code path and tests, and it protects nothing the
automatic check does not: both end in the same `cosign verify-blob` with the
same identity, and the automatic one cannot be skipped or mistyped. The hand
check moves to where it cannot be automated: the `cosign` binary, which
nothing on the machine can vouch for. So from step 1.7
`packages.codex.sha256` and `packages.codex.verified_sha256` are removed, and
`hold` means "install exactly `version`, checked like any other". Until
step 1.7 the built path stands, so that 1.2 and 1.5 merge unchanged in this
respect and Cramer can still hold 0.172.0 by hand if he wants Codex on Linux
before 1.7.

**`packages.codex.version` is the baseline in both modes** (N10): the version
the launcher's lists were last judged against, 0.172.0 today. `hold` installs
exactly it. `latest` installs it first on a machine with nothing installed,
never installs anything older, and moves on from there.

**How "latest" is found (step 1.7).** What the release list looks like, all
observed on 2026-12-06 [S32]:

- GitHub's API allows 60 requests an hour without a token, counted per
  address [S30]; the response headers say the same.
- Listing releases is not workable. Every release carries 194 assets, so a
  page of 30 releases is 12.3 MB, 29 of those 30 are prereleases (about
  twelve a day), so a stable release that is 7 days old sits several pages
  down. `releases/latest` returns one release (370 KB), but with a stable
  release about every three days it is almost never 7 days old.
- `git ls-remote --refs --tags https://github.com/openai/codex.git` returns
  every tag, 1,663 of them in 118 KB, uses none of the API allowance and
  needs no token (ran).
- The signature bundle is a release asset of 8.5 KB, downloadable without
  the API, and carries the time of signing.

So discovery uses no token and at most one API request per upgrade attempt:

1. **At most once every `check_interval_hours` (12)**, recorded in
   `~/.local/state/codex-launch/install.json`; `make codex-update` forces a
   check. In between the script prints its one "installed" line and touches
   no network, as today.
2. **Tags.** `/usr/bin/git ls-remote --refs --tags <the URL above>`, with an
   environment built from nothing (`GIT_CONFIG_GLOBAL=/dev/null`,
   `GIT_CONFIG_NOSYSTEM=1`, `GIT_TERMINAL_PROMPT=0`, a fixed `PATH`), HTTPS
   as the only protocol allowed, and a timeout. **It is run from a new,
   empty directory with repository discovery off** (review of revision 5,
   B4): the working directory is one the installer has just made,
   `GIT_CEILING_DIRECTORIES` names it so that git does not look above it,
   and no `GIT_DIR` or `GIT_WORK_TREE` is passed. `chezmoi apply` can be
   started from inside any repository, and a repository's own configuration
   can rewrite the URL (`url.<base>.insteadOf`), name a credential helper
   or a proxy, or set `core.sshCommand`; `GIT_CONFIG_GLOBAL` and
   `GIT_CONFIG_NOSYSTEM` do not switch a local configuration off. With no
   repository found, none applies. The installer's tests start it from
   inside a repository whose configuration rewrites the URL and check that
   the request still goes to the pinned one. Only lines whose ref is
   exactly `refs/tags/rust-v<x>.<y>.<z>` are kept. Candidates are the
   versions above the installed one, not on `packages.codex.skip`, and not
   followed by a later `<x>.<y>.*` (a patch release replaces the release it
   patches, whether or not the patch is old enough yet).
3. **Age, as a hint.** Newest candidate first, at most ten: fetch its
   `.sigstore` bundle and read `integratedTime`. No bundle (HTTP 404) means
   the release or its assets are gone: next. Younger than `min_age_days`:
   next. The first one old enough is the candidate for this run. A version
   whose check is already recorded as held, for the lists and configuration
   as they are now, is passed over with its one line (7.3), and the next
   older one is tried: Linux moves as far forward as the rulings allow.
4. **One API request**, `GET /repos/openai/codex/releases/tags/rust-v<V>`:
   the release must exist, be neither a draft nor a prerelease, and have
   been published at least `min_age_days` ago. A release that fails this was
   withdrawn or is not what the tag list suggested: skipped. HTTP 403, 429
   or 5xx: one line, exit 0, what is installed stays. No upgrade happens
   without this answer.
5. **Download and verify** (below), then the pre-switch check (7.3).

**When the version that is installed turns out to be bad** (review of
revision 5, B5). Two cases, and they are treated differently because one
is his reviewed word and the other is something the network said.

- **`skip` names the installed version.** `skip` means "never run this
  version", and it is a value in this repo that went through the gate, so
  here, and only here, `latest` moves backwards. At the next apply the
  installer takes the newest kept install that is not on `skip` and not
  below the baseline, runs the pre-switch check on it, and repoints
  `current` on a pass, with one line:
  `[install codex] Codex 0.174.0 is on the skip list. Back on 0.172.0.`
  If there is no such install, or it does not pass, `current` is left
  alone, the checker fails on a `current` whose version is on `skip`, and
  the launcher refuses to start it:
  `[install codex] Codex 0.174.0 is on the skip list and there is no earlier install to go back to. Codex will not start until a newer release passes, or mode: hold names a version.`
  No answer is better than a version he has said is wrong. Nothing is
  deleted; the skipped install stays on disk until `make codex-prune`. On
  macOS under the cask there is no kept install, so a skipped cask version
  is the refusal.
- **The installed release has been withdrawn upstream.** At each check the
  installer looks at the installed version too: its tag missing from the
  tag list, its signature bundle answering 404, or the API reporting it as
  gone, a draft or a prerelease (one more request, when the allowance has
  one). Any of them prints one line at every apply until it stops being
  true:
  `[install codex] Codex 0.172.0 is installed and OpenAI no longer publishes it (tag gone). It keeps running. To leave it, add it to skip.`
  **It keeps running**, because this signal comes from the network and
  nothing verifies it: whoever can make a release look withdrawn could
  otherwise take Codex away or push it back a version. Acting on it is one
  gated line in `skip`. A patch release over the installed version needs
  no line of its own: it is the next candidate.

**What is trusted, and from when.** Nothing the installer fetches is trusted
for what gets installed until `cosign` has passed. Before that, fetched data
can only make the installer skip, wait or refuse:

| What | From | Used for | Trusted |
|---|---|---|---|
| Tag names | `git ls-remote`, HTTPS | Which versions to look at | No: a hint. A false list can hide a release or name an old one; the installer never goes below what is installed |
| `integratedTime` before verification | The bundle, a release asset | Skipping a release that is too young without downloading 190 MB | No: a hint. It is read again after verification |
| `draft`, `prerelease`, `published_at` | The API | Refusing a withdrawn or young release | Only to refuse. They can never make a release acceptable |
| Asset `digest` and `size` | The API | An early "this download is damaged" message | Only to refuse |
| The archive | A release asset | What gets installed | **Only after `cosign verify-blob` exits 0** for the identity of this tag |
| `integratedTime` after verification | The same bundle | **The age that counts.** The log's signature covers it, and `cosign` requires it to fall inside the certificate's ten-minute life (source, verbatim: `VerifySET` and `CheckExpiry` in cosign v3.1.6 [S31]) | As far as Sigstore is: the certificate authority and the log would both have to lie to backdate it. A re-signed or replaced asset has a new time, so "replaced since publication" needs no separate check |
| Issuer, identity, repository, trigger | `packages.codex.signing`, his own commit | The values `cosign` must find | The trust anchor |
| The `cosign` binary | sigstore's release, held to `packages.cosign.sha256` | Running the verification; it carries Sigstore's root of trust | The trust anchor: his hand check of the pin |

**Verification, as the installer runs it (step 1.7).**

- `cosign` is fetched only when there is something to verify, into
  `~/.local/share/codex/tools/cosign-<version>-<sha12>`, never onto `PATH`.
  Its SHA-256 is computed **on every use** and must equal
  `packages.cosign.sha256.<arch>`, which must equal
  `packages.cosign.verified_sha256.<arch>`. Either mismatch refuses, and so
  does an empty value: with no vouched `cosign`, nothing installs, and the
  script says so in one line, as it does today for an unverified pin.
- The command, nothing added and nothing dropped:

  ```
  cosign verify-blob --bundle <asset>.sigstore \
    --certificate-oidc-issuer <signing.issuer> \
    --certificate-identity <signing.identity, with this version in it> \
    --certificate-github-workflow-repository <signing.repository> \
    --certificate-github-workflow-ref refs/tags/rust-v<version> \
    --certificate-github-workflow-trigger <signing.trigger> \
    <asset>
  ```

  The trigger is `push` (review of revision 5, B1): both bundles read
  show it (observed), and the flag is among `verify-blob`'s documented
  flags in v3.1.6 (source, verbatim: `doc/cosign_verify-blob.md` [S31]). It
  refuses a signature made by the same workflow at the same tag when the
  run was started some other way, by hand or by another workflow, which
  the identity and the ref alone would accept.

  Never `--insecure-ignore-tlog`, `--insecure-ignore-sct`, `--key` or a
  `-regexp` form of an identity flag. No `--new-bundle-format`: it is not
  among `verify-blob`'s documented flags in v3.1.6, whose code takes the
  old-format path by itself when the bundle is not in the new format (source,
  verbatim [S31]). Revision 4 and the comment in 1.2's `packages.yaml` still
  name that flag; step 1.7 corrects the comment.
- **Its environment is built from nothing**: a `HOME` and a `TUF_ROOT` that
  are new, empty directories inside the staging directory, a fixed `PATH`,
  and no other variable. cosign reads `SIGSTORE_ROOT_FILE`,
  `SIGSTORE_REKOR_PUBLIC_KEY`, `SIGSTORE_CT_LOG_PUBLIC_KEY_FILE`, `TUF_ROOT`,
  `TUF_MIRROR` and `TUF_ROOT_JSON`, each of which replaces part of what it
  trusts (source, verbatim: `pkg/cosign/env/env.go` [S31]), and an inherited
  one, or a `~/.sigstore` cache left by something else, would decide the
  verification. Starting empty means every run fetches Sigstore's signed
  metadata again, starting from the root built into the binary (inferred;
  V30).
- **The cost of starting empty, and what V30 has to settle** (review of
  revision 5). A TUF client that remembers nothing cannot tell fresh
  metadata from an old, validly signed copy replayed at it, so a new
  `TUF_ROOT` per run may give up the rollback protection a kept one has
  (the reviewer's inference; I agree, and have not run it). The reviewer's
  remedy is a pinned `--trusted-root` file, and V30 evaluates it. One fact
  against it, to check first: on the old-bundle path of `verify-blob` in
  v3.1.6 the flag is refused outright, "--trusted-root only supported with
  --new-bundle-format" (source, verbatim: `verify_blob.go` [S31]), and
  Codex signs old-format bundles on purpose (above). If V30 confirms that,
  the choices, in the order I would take them:
  1. **A kept `TUF_ROOT` that only the installer writes**, under
     `~/.local/share/codex/tools/`, which no sandbox can write once A5 is
     in. It keeps rollback protection and costs a directory of state that
     can go stale or be damaged; the installer falls back to refusing, not
     to an empty one.
  2. **Pinned key files** through `SIGSTORE_ROOT_FILE` and
     `SIGSTORE_REKOR_PUBLIC_KEY`, vouched in Cramer's commit like the
     `cosign` hash. No network for the roots at all, at the price of two
     more hand-checked values that expire on Sigstore's schedule.
  3. **An empty `TUF_ROOT` per run**, as drafted, with the weakness stated.

  Until V30 has run, the design stays at 3 and `latest` is not on. Which
  of the three it becomes is decided at the 1.7 gate with V30's result,
  not by the engineer.
- Exit 0 is the only pass. Anything else refuses the release for this run
  with cosign's last line, sanitised. The installer itself exits 0 and
  leaves the refusal in `last_attempt`, for `selftest-codex` to report
  after it has checked `current` (below; A6). No result is kept against the
  release, so the next check tries again. A network fault while cosign
  fetches Sigstore's metadata looks the same to the installer, which has
  only cosign's exit status and a message whose wording it should not
  build on to tell them apart. It is recorded as `unverified`, the
  integrity failure it might be, and not as `unreachable` (the table
  below; R3). The installer has just reached GitHub in the same run when
  it gets this far, so the case is a fault on Sigstore's side alone, and
  with pinned key files (choice 2 above) cosign fetches no roots and the
  case does not arise.
- After a pass the installer reads the bundle again: `integratedTime` must be
  at least `min_age_days` ago, and the hash in the log entry must be the
  archive's. Then it unpacks, as built.

**What an attacker can and cannot do.** "Signed" below means signed by
`rust-release.yml` of `openai/codex` running at the tag being installed.

| Attacker | Can | Cannot |
|---|---|---|
| **On the network path**, including one whose certificate the machine accepts (a proxy, a planted CA) | Stop upgrades, or delay them, by blocking or by replaying an old tag list. Hide that a release was withdrawn, so that a signed release OpenAI pulled is installed once it is old enough. Fail an apply. See which version is fetched | Get anything installed that is not signed. Install a version older than the one installed. Make a release look older than its signature. Change which signer is accepted. Supply its own `cosign`: the hash is pinned in this repo |
| **In control of a GitHub release** of `openai/codex`, or of GitHub's storage, but not of the workflow | All of the above. Replace or delete assets, which refuses the release. Offer old signed assets under a new tag, which fails on the identity | The same list. An asset it replaces fails verification unless it is signed, and then it has a new signing time and waits `min_age_days` again |
| **Able to push a `rust-v*` tag that runs the release workflow** on a commit of its choosing: a compromised maintainer account, CI, or an insider. (With the trigger pinned to `push`, B1, a run of that workflow started by hand at an existing tag no longer qualifies) | **Obtain a valid signature for anything.** `cosign` does not help: the identity names a workflow path and a tag, not what the workflow builds. The pre-switch check runs that binary, outside any sandbox, to read its help, so the check is itself code execution. After `min_age_days` the binary runs as Cramer | Skip the delay. That is the only control here: `min_age_days` for someone to notice, and the installer honours a withdrawal it can see (a deleted release or asset, a draft or prerelease flag, a patch release, an entry in `skip`) |
| **In control of Sigstore's certificate authority or log** | Mint a certificate for the pinned identity, and so sign anything; it still has to be served, which takes one of the rows above | - |
| **An agent's branch in this repo** | Propose a different signer, `cosign` hash, delay or mode | Land it unseen: every such value is a gate trigger, and the trust anchor needs a commit of Cramer's own (gate rules below) |
| **A process running as Cramer outside a sandbox** (3.8) | Everything, as before: rewrite the installer's state, the kept installs, a probe record | - |

Two things this table makes plain. The delay is the only defence against a
release that is signed and bad, and it works only if the fault is noticed
and the release is withdrawn in a way the installer can see. And the checks
before the switch are not a defence against a hostile binary at all: they
test whether an honest release changed something, and they execute it to
find out.

**The script as built** (`.chezmoiscripts/run_after_install-codex.py.tmpl`,
Python, Linux only: it renders empty on macOS). This is `hold` mode with
Cramer's own verification, and it is what runs until step 1.7. It is
`run_after_`, so it runs on every apply. In order; "refuse" is exit 1 as
built, which stops the apply before the self-test and changes at step 1.5
(A6, below), and every refusal leaves `~/.local/share/codex` as it was:

1. An architecture other than `amd64` or `arm64` has no Linux release: one
   line, exit 0.
2. A mode other than `hold`, a version that is not `x.y.z`, or no 64-digit
   SHA-256 for the architecture: refuse. No digest, no install. Because an
   empty hash is refused here, two empty values never count as verified.
3. `verified_sha256.<arch>` is not `sha256.<arch>`: one line, exit 0, nothing
   downloaded.
4. Already installed (the stamp matches and `current` points at it): one
   line, no network.
5. `/usr/bin/bwrap` is missing: refuse. If AppArmor restricts user namespaces
   and the `bwrap-userns-restrict` profile is absent, print the four `sudo`
   commands that load it.
6. A kept earlier install of the same archive: repoint `current`, no
   download. A directory in the way that does not carry this archive's stamp:
   refuse. Nothing is ever overwritten.
7. Download into a `.staging.*` directory beside the target, capped at 1 GiB
   while streaming, and check the SHA-256. No network, HTTP 403, 429 or 5xx:
   one line, exit 0, what is installed stays. Any other status: refuse.
8. **Unpack safely.** Every entry is a regular file or a directory at a plain
   relative path; `..`, absolute paths, links, devices, FIFOs and a second
   entry for one path refuse the archive. `bin/` and `codex-path/` hold exactly
   the files of section 1; `codex-resources/` is open, plain files only. At
   most 50,000 entries and 4 GiB. Files are created exclusively, modes are
   reduced to 0755 or 0644, owners and times are dropped, and a missing
   required file refuses. OpenAI's installer does none of this [S25].
9. Write the `.installed` stamp (`<version> <asset> <sha256>`), rename the
   package to `~/.local/share/codex/<version>-<sha12>/` (`<sha12>` is the first
   12 digits of the archive's SHA-256, so another archive under the same
   version gets its own directory), repoint `current` in one rename, and keep
   the two newest earlier stamped installs.

It does not use OpenAI's installer, which edits shell profiles and writes an
auto-update marker [S25]. `check_for_update_on_startup = false`.

**Codex has an update channel of its own, and this design only holds if it
is off.** The review of step 1.4 found that a default Codex starts a
background server whose updater runs that same installer script,
`https://chatgpt.com/codex/install.sh`, five minutes after it starts and
then hourly (7.2, item 3a; the review's reading of the source, nothing
run). Everything in this section, the pinned signer, the delay, the check
before the switch, is about one path by which a binary arrives. That
updater is another, with none of them. So "the installer is the only thing
that changes which Codex runs" is an invariant of `latest` and of `hold`,
and it is held in four places: the managed configuration keeps the server
from starting (`features.daemon_auto_start = false`); the managed settings
file keeps its updater off however it was started; the launcher starts
every session with `--no-daemon` and refuses the subcommands that start a
server (6.3); and the checker fails, before and after a switch, on any sign
that one ran (7.3, check 21). Two consequences for following releases:

- **Each of those four is tied to a name a new version can change**: a
  feature key, a JSON key, a flag, a path. A renamed feature key fails open
  (7.2). That is why the checker reads the feature's state from the binary
  and does not trust the file (7.3, check 18), and why a new feature that
  is on holds the upgrade: `daemon_updates`, new in 0.173.0 and on by
  default, is the first one it will meet, and nobody has read what it does.
- **The launcher runs `current`, and only `current`.** If the updater ever
  did run, what it installed would be somewhere else (`~/.codex/packages/`,
  or wherever the script puts it), not the binary the launcher starts, as
  long as nothing puts that location ahead of `~/.local/bin` on `PATH`. The
  script edits shell profiles [S25], so that cannot be assumed either; the
  checker's "`codex` on `PATH` is the launcher" line is what would notice.

**Probes: after the switch as built, before it from step 1.7.** Revision 3
had the script probe the unpacked binary and switch `current` only on a pass.
As built, the script switches and writes no probe record; the self-test
(step 1.5) probes `current` afterwards, and until it records a pass the
launcher refuses the new binary. Revision 4 kept that for `hold` and made
probe-before-switch a precondition for `latest`, where an unattended upgrade
that fails a probe would take Codex away. **From step 1.7 both modes check
before the switch**, because one way of activating a release is less to test
than two:

1. The verified archive is unpacked, stamped and renamed to its final
   directory, `~/.local/share/codex/<version>-<sha12>/`. `current` is not
   touched. The binary is checked at the path it will run from.
2. The installer runs the deployed checker on it,
   `~/.local/bin/codex-selftest --binary <that directory>/bin/codex` (7.3).
   The checker does not read `current` at all.
3. **Pass** (exit 0): the checker has written the probe record for that
   binary. The installer repoints `current` in one rename, then asks the
   launcher for its key (`codex --launcher-probe-key`) and requires the new
   binary's hash and an existing record; if not, it points `current` back
   and refuses. It keeps the two newest earlier installs.
4. **Held** (exit 3): the new version has something nobody has judged (7.3).
   `current` stays. One line, exit 0:
   `[install codex] Codex 0.174.0 is held: 2 items nobody has judged (flag --cloud, flag --env). Still on 0.172.0. See: codex --launcher-status`.
   The checker has recorded what it found, against the lists and the
   configuration as they are now. The directory is kept, so when a ruling
   changes either, the next apply checks it again without a download.
5. **Fail** (any other exit): a probe failed on the new binary. `current`
   stays, one line, and the result is recorded the same way so that
   the 190 MB is not fetched again until something changes. **The installer
   still exits 0** (next paragraph).
6. A machine with nothing installed takes the baseline version first (above)
   through the same steps. If that is held or fails there is no Codex on the
   machine, which is the state today.

**A candidate that fails must not cost the check of `current`** (review of
revision 5, A6). The two after-scripts run in name order, `install-codex`
then `selftest-codex`, and chezmoi stops at the first script that exits
non-zero: the later one does not run (ran, chezmoi 2.74.1, two scratch
scripts). As first drafted, a candidate that failed verification or a probe
made the installer exit 1, and the self-test of the version actually in use
was skipped in that apply; if the same apply had changed the configuration,
`current` was left without a record and Codex refused to start, for a
release it was not even running. So:

- **The installer exits 0 on every outcome that is about a candidate**:
  unreachable, withdrawn, too young, unverifiable, `cosign` missing or
  unvouched, a bad archive, held, failed. It prints its one line and writes
  the outcome into `install.json` (`last_attempt`: the version, the result,
  the reason, the time). It exits non-zero only when it cannot write that
  state.
- **`selftest-codex` runs next, always, and checks `current` first.** Then
  it reads `last_attempt`, and if this apply's attempt ended in an
  **integrity failure** it prints the line again and exits 1. The apply
  still ends in an error for a release that failed; it ends there after
  `current` has been checked and has its record.
- **Which results end the apply in an error, and which do not**
  (re-review of revision 5, R3). If every result did, every apply would
  end in an error for as long as a release is merely waiting, and an error
  that is always there stops being read. `last_attempt.result` is one of:

  | Result | Meaning | `selftest-codex` exits 1 |
  |---|---|---|
  | `none`, `installed` | Nothing to do, or the switch was made | No |
  | `unreachable` | No network, a timeout, HTTP 403, 429 or 5xx, from GitHub or while fetching `cosign` | No |
  | `too-young`, `withdrawn`, `skipped` | Not old enough yet; gone, a draft, a prerelease or replaced by a patch release; on `skip` | No |
  | `held` | The checker found only items nobody has judged (exit 3) | No |
  | `unvouched` | `packages.cosign.verified_sha256` or a `signing` value is empty; as built, `verified_sha256` for the pin is empty | No |
  | `unverified` | `cosign` did not exit 0: a refused signature, identity, trigger or bundle, or `cosign` unable to finish | **Yes** |
  | `bad-tool` | The fetched `cosign` does not have the pinned hash | **Yes** |
  | `bad-archive` | The archive's hash is not the one in the log entry or in the pin; the unpack refused an entry; a directory in the way without this archive's stamp | **Yes** |
  | `failed` | The checker failed on the candidate (exit 1), or the launcher did not confirm the switch and `current` was put back | **Yes** |
  | `bad-pin` | `packages.codex` or `packages.cosign` is malformed | **Yes** |

  The five that do not are states a correct setup sits in for days; each
  still prints its one line at every apply. The five that do mean
  something was not what it claimed to be, or that this repo's own values
  are wrong.
- **Step 1.5 makes the same change to the installer as built**, whose
  refusals (a malformed pin, a directory in the way, a bad checksum, a
  hostile archive) exit 1 today. It is the one change 1.5 makes to the
  installer.
- **What a remembered result suppresses.** A `held` or `failed` result
  kept for a candidate suppresses the download of that archive and nothing
  else. It never suppresses the check of `current`. And the two are
  re-checked differently, from the copy already on disk: a held candidate
  when the lists or the configuration change, since its findings cannot
  change otherwise; a failed one at every check interval, since a probe
  can fail for a reason outside the release (`bwrap`, AppArmor, a full
  disk). The second half is my reading of the review's "a `failed` record
  suppresses the download, never the re-check".

**The install log** (review of revision 5, B2). Under revision 4 every
archive that ever ran was a hash in a commit of Cramer's: the history of
`packages.yaml` was the record of which Codex ran when. `latest` removes
that commit, and with it the record. In its place the installer keeps
`~/.local/state/codex-launch/installs.jsonl`, one JSON object per line:

- **Written** once for every release that reached verification, whatever
  came of it, and again when `current` moves, including a move back under
  `hold`.
- **Fields:** the time (PT); the mode; the version; the archive's SHA-256;
  the transparency log's index for the signature and its signing time
  (`integratedTime`); the `cosign` version and hash that verified it; the
  release's `published_at` as the API gave it; the checker's result, with
  the number of findings; the time `current` was switched, or null; and the
  version `current` pointed at before.
- **Append-only by construction of the writer**: opened for append, one
  line per write, never rewritten or truncated by the installer, and
  **`make codex-prune` does not touch it**, nor does anything else here.
  It grows by a few hundred bytes per release.
- **What it is worth.** A sandboxed agent cannot write it (the directory is
  among the `read` extras). A process running as Cramer outside a sandbox
  can, as it can everything else (3.8), so the file is a record and not
  evidence against that process. The log index is what makes a line
  checkable later by someone else: the entry it names is in a public log
  the machine does not control.
- `codex --launcher-status` prints the last line.

Only the installer writes `current`, and only the checker writes probe
records. The way back from a bad upgrade is `mode: hold` with the earlier
`version`: the kept install is repointed without a download, and it passes
the check again unless the configuration has moved past it.

**`cosign` itself** is the one binary whose trust is a hand-set pin (N5).
`packages.cosign` holds a version, a `sha256` and a `verified_sha256` per
architecture. As built **nothing reads it and nothing installs `cosign`**;
from step 1.7 the installer fetches it and runs it as described above. The
hashes pinned on the 1.2 branch for v3.1.6 are the ones GitHub's API reports
for that release's `cosign-linux-amd64` and `cosign-linux-arm64` today
(observed 2026-12-06 [S34]; integrity only). **Vouching for it is Cramer's,
once per `cosign` version**, and it does not depend on the machine: one check
on his Mac is carried to Linux by the SHA-256. The steps are in the comment
on `packages.cosign` in `packages.yaml`; what the reviews fixed about them:

- Use a `cosign` from an origin that is not this pin's: `brew install cosign`,
  or `go install` of the pinned version through the Go checksum database.
- With that independent `cosign`, check the pinned `cosign-linux-<arch>`
  against its own release bundle (`cosign-linux-<arch>.sigstore.json`), with
  the identity sigstore publishes for its releases, never with the binary
  being checked. Then put its SHA-256 in `packages.cosign.verified_sha256`.
  I did not find that identity in the cosign README at v3.1.6. **Finding it
  is a precondition, not a note** (review of revision 5, B3; the first
  draft let step 1.7 "say it could not"). Without a primary source from
  sigstore for the identity its releases are signed with, the check above
  compares the binary with an identity somebody guessed or copied from the
  bundle being checked, which vouches for nothing. So: step 1.7 finds the
  page, on a sigstore-owned site or repository, names it in the comment on
  `packages.cosign` with the date it was read, and Cramer checks against
  that. If no such page can be found, **the pin cannot be vouched and
  `latest` stays off**; Codex on Linux then stays on `hold` with his hand
  verification per version, as built, and the question returns to design
  (a different verifier, or a `cosign` taken from a channel that has its
  own provenance, such as the Go checksum database, are the two directions
  I would look at).
- In the same commit he fills `packages.codex.signing`: the issuer, the
  identity with `{version}` where the version goes, the repository and the
  trigger. The
  values are the ones in the two bundles above. This is the other half of
  the trust anchor: which signer the vouched tool must find.
- Never `--insecure-ignore-tlog`; never drop or loosen an identity flag.

A new `cosign` version is needed only when the pinned one stops verifying
(Sigstore retires what it relies on, or Codex's bundles change format). The
installer then refuses every new release and the installed Codex keeps
running, until he vouches for another.

**Gate rules for the two pins** (from the reviews of step 1.2, restated by
the review of revision 4, C9; rules 4 to 6 and the split in rule 2 are new
in revision 5, and rules 3, 5 and 6 carry the changes its review required):

1. **Any change to `packages.codex` or `packages.cosign` is a security-gate
   trigger.** These blocks decide which binary runs on regulated repos. That
   includes `mode`, `version`, `min_age_days`, `check_interval_hours` and
   `skip`: an agent's branch may propose any of them, and each is reviewed.
   A branch that lowers `min_age_days` or changes `mode` says so in its
   first line.
2. **The trust anchor arrives only in a commit of Cramer's own:**
   `packages.cosign.verified_sha256`, `packages.codex.signing.*` and
   `packages.codex.macos_team_id`, and, until step 1.7 removes it,
   `packages.codex.verified_sha256`. Each records something a person checked.
   **`packages.codex.version` is no longer one of them from step 1.7**: the
   installer verifies whatever version it names. The test has
   two halves and needs both (D2): the value was introduced by a **non-merge
   commit on the first-parent line of his branch, and that commit's author
   and committer addresses are his**. What each half does not catch:
   - The address half alone does not tell agent work from his. Agent commits
     carry his address as author and committer and a good signature (ran, on
     the four commits of this revision). Agent work merged locally arrives by
     `--no-ff` merge, on the second parent, and it is the first-parent half
     that stops it.
   - The first-parent half alone does not stop a GitHub squash merge, which
     puts an agent's change on the first-parent line as a non-merge commit.
     A squash rewrites the committer, and it is the address half that stops
     it.
   - **Neither stops** a commit made in his checkout by `spike-engineer` or
     `solo`: it is on the first-parent line with his addresses. Those run
     only when he starts them, and the rule leans on that.

   An agent branch that fills in or changes one of these values is refused,
   not reviewed. No agent copies `sha256` into `verified_sha256`.
3. **More gate triggers in this repo:** any change to
   `.chezmoidata/agent-secrets.yaml`, which decides what both tools may read;
   to anything under `.chezmoitemplates/agent-secrets/`, which holds the two
   partials that turn that list into denies (`claude-read-denies` for
   Claude, `codex-deny-tables` for the Codex profiles); to
   `tests/golden/claude/settings-deny-floor.json`, the floor the rendered
   deny list is held to; and to the lines of `AGENTS.md` that state these
   rules. A change to a partial or to the floor can take a deny away with
   the list untouched, which is why the directory is named whole and not
   file by file (review of revision 5, A2: the first list left
   `codex-deny-tables` out). The
   secrets triggers are in force now that step 1.3 is on `main`; their lines
   in `AGENTS.md` are not written until step 1.5, and in between the
   orchestrator applies them by hand.
4. **A ruling goes through the gate** (7.4). A ruling is the change that lets
   a held version through: a word placed in one of the launcher's sets, a
   feature added to the judged list, or a key set in the managed
   configuration. An agent may prepare one; nothing in it needs a commit of
   Cramer's own. The reviewer checks each new entry against the source at
   the tag, verbatim, not against the summary the checker printed. **The
   first line of a ruling says which of its entries let something pass**
   (review of revision 5, A3), as against the ones that refuse:
   `ruling 0.174.0: passes feature mcp_connection_sharing; refuses --cloud, --env`.
   A ruling that passes nothing says "passes nothing". The line is checked
   against the diff of the floor file (rule 6), which cannot be worded
   around.
5. **The launcher, the checker and the installer are gate triggers as
   files** (`dot_local/bin/readonly_executable_codex.tmpl`,
   `dot_local/bin/readonly_executable_codex-selftest.tmpl`,
   `.chezmoiscripts/run_after_install-codex.py.tmpl`,
   `.chezmoiscripts/run_after_selftest-codex.py.tmpl`): together they decide
   which binary runs and what it is started with. **So is everything under
   `private_dot_codex/` and under `.chezmoitemplates/codex/`, named as
   directories** (review of revision 5, A2). Each file there can remove a
   deny, add an `allow`, or open a second way for a binary to arrive:
   `modify_private_config.toml` decides what survives in `config.toml`;
   `solo.config.toml.tmpl` picks a permission profile; `rules/envious.rules.tmpl`
   is where an `allow` rule would be written; `.chezmoitemplates/codex/config.toml`
   and `app-server-daemon/settings.json` keep Codex's own updater and its
   daemon off (7.2, item 3a). A file added to either directory later is a
   trigger without anyone remembering to list it. **Wherever the launcher's
   lists live is a trigger too**: they are constants in the launcher today,
   and if they move to a data file (6.4), that file, and the floor file of
   rule 6, carry the same rule from the commit that moves them.
6. **The launcher is held to a floor file, and the floor is a trigger**
   (review of revision 5, A3). "A ruling only ever adds a refusal or moves
   a word between sets" was prose in the first draft of this revision;
   nothing stopped a change from quietly dropping a refused word. Step 1.5
   adds `tests/golden/codex/launcher-floor.json`, in the manner of the
   Claude deny floor of step 1.3:
   - **What it holds**, in two halves. *Refuses*: every refused word (the
     refused and unjudged flags, the short-flag rule, the refused and
     unjudged subcommands, the refused verbs under each subcommand) and
     every refused environment name and the refused prefix. *Passes*: the
     `-c` key allowlist, the environment exceptions, the features judged
     acceptable when on (`JUDGED_FEATURES_ON`), the managed keys a
     version is allowed not to know (`MANAGED_KEY_VERSIONS`; 7.3), **the
     judged approval values, and `JUDGED_HELP`** (re-review of revision 5,
     R2): a new approval value lets a way of approving through, and a new
     help digest lets a changed word through, so each is a line added that
     the ruling's first line has to name. The help texts those digests are
     of sit beside the floor in `tests/golden/codex/judged-help.json` (7.3,
     check 1).
   - **`tests/golden/codex/` is a gate trigger as a directory** (R2), for
     the floor, the help texts and whatever joins them.
   - **The test** (in `make test`, on the source tree, no Codex needed)
     loads the launcher as a module and requires **equality** in both
     halves. So a refusal cannot be removed, and a key, a variable, a
     feature or a tolerated key cannot be let through, without the floor
     changing in the same commit.
   - **What a reviewer reads:** the floor's diff. A line removed from the
     *refuses* half, or a line added to the *passes* half, lets something
     pass, and has to be named in the ruling's first line (rule 4). The
     other two directions are tightenings.
   - A word moved from an unjudged set to a known one is a line removed
     from the floor: it is the commonest way a ruling lets something pass.
   - If the launcher becomes an allowlist (N19), the *passes* half grows to
     hold everything the launcher will let through and becomes a ceiling,
     and the word lists leave the *refuses* half. 6.3.1 has the table for
     each variant.

Nothing enforces these rules mechanically today:
`tests/codex-install-test.py` checks only that `verified_sha256` is empty or
equal to `sha256`, and the Claude orchestrator's gate section does not name the
pins. Step 1.5 writes the rules into this repo's `AGENTS.md`, read from
Cramer's branch as the marker is (they are this repo's triggers, so they
belong there and not in the user-level orchestrator text; if he prefers the
orchestrator text, it is the same few sentences). On the Codex side this repo
is regulated, so `crew integrate` already requires a review of every branch;
refusing a branch that changes a value under rule 2 is a check `crew integrate`
needs at step 3.3, and how a repo declares such lines to `crew` is not designed
yet.

**Which `bwrap`.** Codex uses the first `bwrap` on `PATH` and falls back to the
bundled `codex-resources/bwrap` only when there is none [S10][S25]. The design
uses the **system** one: `bubblewrap` joins the apt list, so its provenance is
apt's, and the launcher refuses to start unless `bwrap` resolves to
`/usr/bin/bwrap` (a `bwrap` planted earlier on `PATH` would *be* the sandbox).
The bundled copy is inside the signed archive, so it is covered by the same
signature check, and is never the one used.

**AppArmor on Ubuntu 24.04.** `bwrap` needs the `bwrap-userns-restrict` profile
loaded [S10]. The installer prints the four documented `sudo` commands for
Cramer to run when the restriction is on and the profile file is absent
(built). The self-test checks that `bwrap` can actually create a namespace and
prints the same commands when it cannot (step 1.5). Neither ever prints or
suggests `kernel.apparmor_restrict_unprivileged_userns=0`, which OpenAI's page
offers as a fallback, and the self-test fails if that sysctl reads 0 on a
release whose default is 1.

**macOS.** The cask stays, so macOS runs whatever version Homebrew has
(N11). Homebrew checks the cask's SHA-256. The checker additionally runs
`codesign --verify --strict` and compares the Team ID with
`packages.codex.macos_team_id` (V24; step 1.5 adds the key, which step 1.2 did
not need). An empty value fails the check (C8), so Codex does not start on
a Mac until Cramer has pinned the ID, in a commit of his own (gate rule 2
above). Reading the ID from the installed binary
alone is trust on first use, so before it is pinned it is cross-checked against
the Team ID on another OpenAI-signed app obtained separately. I did not find the
ID in a primary source and have not written one here.

**macOS already follows the latest release, and that is the problem to
reconcile with N11.** What the cask does, observed on 2026-12-06 [S21]: it
was at 0.174.0, the release of two days before; it downloads
`codex-package-<arch>-apple-darwin.tar.gz` from the same GitHub release and
holds it to a SHA-256 in the cask; it links `bin/codex` into Homebrew's
`bin`. The macOS assets have no `.sigstore` bundle, so there is nothing for
`cosign` to check.

**Which binary the launcher runs on macOS, stated plainly** (the review of
step 1.4 asked): `/opt/homebrew/bin/codex` on arm64 and `/usr/local/bin/codex`
on amd64, a rendered absolute path, which is the link the cask makes into
its own package directory (6.3, check 1; read in the launcher at 84e700b).
**The cask is not pinned.** `brew upgrade`, and the `brew bundle` this
repo's package script and `make brew` run, replace what that link points
at, with no part played by the installer or the launcher: on macOS Homebrew
is an update path outside the launcher. What the launcher does about it is
after the fact: the probe record is keyed to the binary's hash, so the
replaced binary does not start until the checker has passed on it. What it
does not do is choose the version, delay it, or keep the old one. And
Homebrew's link is itself on `PATH`, behind `~/.local/bin`; run by its full
path it starts Codex with no launcher at all, as 6.3 says of any direct
path.

Against the Linux design that leaves three differences:

| | Linux, `latest` (step 1.7) | macOS, the cask |
|---|---|---|
| Who built it | `cosign`, identity pinned to the tag | Homebrew's SHA-256 (the cask maintainers' record of what GitHub served), and Apple's signature with the pinned Team ID |
| Delay | `min_age_days`, from the signing time | None: the version changes whenever `brew upgrade` or `brew bundle` runs |
| When a new version is held or fails | The old version keeps running | **Nothing keeps running**: Homebrew has replaced the old version, and the launcher refuses the new one |

N11 is decided (2026-12-06): a Mac refuses to start a Codex version that has
not passed the checks. Revision 5 changes what "passed" means, the same way
on both systems: no longer "is version 0.172.0" (old check 14 of 7.3), but
"the checker passed on this binary". So a cask upgrade that adds nothing
unjudged starts with nobody involved, and one that adds something leaves
Codex on the Mac refusing to start, with the launcher's one line, until the
ruling lands. By the second finding at the top that will be most upgrades,
and it is the state at the merge of 1.5: the cask is at 0.174.0, which has
`--cloud`, `--env` and six features on by default that were off or absent in
0.172.0 (7.4).

**The delay protects Linux only** (the reviewer of revision 5). On the Mac
a cask version a few hours old is executed by the checker at the next
apply, outside any sandbox and before anyone has had time to notice a bad
release. Failing closed is the safe direction for what `codex` then
starts, but it is not a defence for the checker's own run. The reviewer's
recommendation on N18 is that step 1.8 is built before Codex is used on
the Mac for regulated repos; that is Cramer's to decide (section 8).

**Step 1.8, optional unless he decides otherwise, gives the Mac the Linux
behaviour** (N18). The
installer, which renders empty on macOS today, gains one more source of a
release: the cask's own package directory.

1. Candidate: the directory Homebrew's `bin/codex` resolves into
   (`Caskroom/codex/<version>/`). Nothing is downloaded.
2. Who built it: `codesign --verify --strict` and the pinned Team ID on every
   executable in it. Age: one API request for the release of that version,
   `published_at` at least `min_age_days` ago. There is no signing time to
   read on macOS, so here the age is GitHub's word (weaker than Linux, and
   said so).
3. Copy the tree to `~/.local/share/codex/<version>-<sha12>/`, plain files
   and directories only, as the unpack step requires; stamp it.
4. The pre-switch check, then `current`, exactly as on Linux.

The launcher on macOS then runs `~/.local/share/codex/current/bin/codex`, as
on Linux, and never the cask's binary directly. A `brew upgrade` changes
nothing until the new version is old enough and has passed, and the copy
that last passed keeps running. Costs: a macOS code path only Cramer can run
for real; whether the package works from a copied directory is unverified
(V33); Homebrew's own `bin/codex` is still on disk and still skips the
launcher, as today. The alternative of dropping the cask and downloading the
macOS archive directly is not proposed: it gives up Homebrew's digest and
adds a download path, for the same Apple signature.

**What is lost against his answer ("latest release")**: a 7-day lag; a
version held back whenever it adds something nobody has judged, which by the
evidence is most of them, until a ruling goes through the gate; a refusal,
with the old version kept, whenever OpenAI changes the archive layout or the
signing workflow. **What is lost against a pin**: two machines can run
different versions, and a release can change behaviour under him in a way no
check sees (7.4).

### 6.3 The launcher (R4)

**Built in step 1.2** (`dot_local/bin/readonly_executable_codex.tmpl`), and
described here as built. `~/.local/bin/codex` is a Python script, ahead of
Homebrew on his `PATH` (`fish_add_path ~/.local/bin`), deployed read-only. It
either refuses, with exit status 126 and one line on stderr, or replaces
itself with the real binary and passes the arguments on untouched. The checks,
in the order `main()` makes them:

1. **Binary.** Found at a rendered absolute path, never by `PATH`:
   `~/.local/share/codex/current/bin/codex` on Linux, Homebrew's `bin/codex` on
   macOS (`/opt/homebrew` on arm64, `/usr/local` on amd64). Missing: refuse.
2. **`config.toml`** under `$CODEX_HOME` (default `~/.codex`): one that does
   not parse refuses. **A missing one does not**; it is read as an empty
   configuration (read).
3. **Arguments** (table below).
4. **Environment** (table below).
5. **`bwrap`** (Linux): the first `bwrap` on `PATH` must resolve to
   `/usr/bin/bwrap`; none at all refuses too, since Codex would fall back to
   its bundled one.
6. **`rules/default.rules`** (3.9): the file is parsed, never run. An `allow`
   refuses when the first word of its pattern, or any alternative for it,
   taken by basename, is `git`, `gh`, `crew`, a shell or interpreter, a build
   tool or package manager, or a command that runs the command named in its
   arguments (`env`, `sudo`, `xargs`, `timeout` and the like; the set is
   `DANGEROUS_COMMANDS`). A rule with no `decision` counts as `allow`. A
   `prefix_rule(...)` call that cannot be read as plain literals refuses, and
   so does a file that does not parse. Other rules files are not judged here;
   they are in the digest. **What this check does not judge (C4; ran):** an
   `allow` on a command outside that set, so one on `curl`, `cat`, `ssh`,
   `docker`, `find` or `kubectl` passes; and a rule not spelled as a direct
   `prefix_rule(...)` call, so an aliased one (`r = prefix_rule; r(...)`)
   passes unread. Check 16 of 7.3 answers both in the self-test, and from
   step 1.5 the launcher itself refuses any `allow` that is not on the 5.4
   list and any statement that is not a plain `prefix_rule(...)` call (N14,
   decided 2026-12-06).
7. **Project** (3.6): refuse when the working directory (the last `-C`/`--cd`,
   else the current one), any directory above it, or the main checkout of its
   linked worktree is marked trusted **and** a `.codex` exists at or above it,
   other than `$CODEX_HOME` itself. A symlinked `.codex` counts. This is the
   wide reading, held until V7 says how Codex keys trust.
8. **Probe record**: one must exist for this binary and this configuration
   (below). None: refuse and say `make codex-selftest`. This is what catches
   `brew upgrade` swapping the binary, or an edited config. From step 1.5 the
   record must also name the launcher's lists as they are now ("Following
   versions", below).

**How arguments are read.** Codex's grammar is not known to the launcher, so
every token before a bare `--` is read as if it could be a flag or a
subcommand, in any position. Everything after `--` is the prompt and is not
read. A prompt word or an option's value that equals a refused word is
therefore refused; it fails closed, and the message says to put the prompt
after `--`. Names are those of Codex 0.172.0.

| Set in the launcher | Refused | How it is matched |
|---|---|---|
| `REFUSED_FLAGS` | Sandbox and profile: `--sandbox`, `--dangerously-bypass-approvals-and-sandbox`, `--yolo`, `--approve-for-me`, `--not-so-yolo`, `--full-auto`, `--add-dir`. Managed config, rules, hook trust: `--ignore-user-config`, `--ignore-rules`, `--dangerously-bypass-hook-trust`, `--trust`, `--enable`, `--disable`. Where the session or a search goes: `--remote`, `--remote-auth-token-env`, `--remote-control`, `--search` | The token up to its first `=` |
| (short form) | `-s <mode>`, `-s<mode>`, `-s=<mode>` | Any token beginning `-s` that is not a long flag |
| `UNJUDGED_FLAGS` | `--cyber-access-program`: its effect is undocumented | As `REFUSED_FLAGS`, until step 1.5 judges it |
| **Not refused yet**; step 1.5 adds them to `REFUSED_FLAGS` (C6) | Three hidden flags of `login`: `--experimental_issuer <URL>` and `--experimental_client-id`, which redirect sign-in, and the deprecated `--api-key [VALUE]`, which puts a key on the command line (source; the spellings are confirmed in the source before they are added). All three pass today (ran) | As `REFUSED_FLAGS` |
| **Not refused yet, and not in 0.172.0**; step 1.5 adds them to `REFUSED_FLAGS` (revision 5) | `--cloud` ("Open the session on Codex Cloud") and `--env <ENV_ID>` ("Use this saved Cloud environment when starting a thread with --cloud"), new in 0.174.0 on the commands that open a session (source, verbatim: `codex-rs/utils/cli/src/cloud_options.rs` at `rust-v0.174.0`). The launcher refuses the `cloud` subcommand for sending work off the machine; this flag does the same and passes today. The Mac's cask is at 0.174.0 | As `REFUSED_FLAGS` |
| `REFUSED_SUBCOMMANDS` | `cloud`, `cloud-tasks`, `update`, `app-server`, `remote-control`, `tcp-tunnel`, `exec-server`, `responses-api-proxy`, `apply`, `a`, `git-credential` | The whole word |
| `REFUSED_VERBS` | After `features`: `enable`, `disable`. After `mcp`: `add`, `remove`, `login`. After `plugin`: `add`, `remove`, `upgrade`, which also covers `plugin marketplace add`, `upgrade`, `remove` | The second word anywhere after the first; a flag may sit between them. `list` and `get` pass |
| `ALLOWED_CONFIG_KEY` | Every `-c`/`--config` override whose key is not `model`, `model_reasoning_effort`, `model_reasoning_summary` or `tui.<name>` (any depth). A key with no `=`, a quoted key and an empty one are refused | Spellings `-c k=v`, `-ck=v`, `-c=k=v`, `--config k=v`, `--config=k=v`. The key is trimmed, split at the first `=` and matched whole |
| `REFUSED_ENVIRONMENT_NAMES`, `REFUSED_ENVIRONMENT_PREFIX` | `OPENAI_BASE_URL`; every variable whose name begins `CODEX_`, except `CODEX_HOME` (`ALLOWED_ENVIRONMENT_NAMES`). From step 1.5 also the proxy, certificate and log variables of N12 (decided 2026-12-06): `HTTPS_PROXY`, `HTTP_PROXY`, `ALL_PROXY` and their lowercase forms, `SSL_CERT_FILE`, `SSL_CERT_DIR`, `RUST_LOG` | Set counts, even to the empty string. `CODEX_HOME` is honoured today, **and that is a gap (D1)**: the digest and the record's path do not depend on which directory holds the files, so a second home that copies the managed files starts on `~/.codex`'s record, with its own plugins, `agents/`, `skills/` and extra `[projects]` keys never self-tested (ran). The 1.5 launcher change refuses a `CODEX_HOME` that does not resolve to the default home |

**Let through, by the reviewer's ruling:** `-p`/`--profile` (a profile is a file
under `$CODEX_HOME`, so it is in the digest; safe only because step 1.5 fails
on an unmanaged profile and on `sandbox_mode` in any layer); `-a`/
`--ask-for-approval` with any value (no value turns the sandbox off, and with
`never` an escalation fails back to the model: the reviewer's reading, not
run; step 1.5 confirms no value approves on its own); `login`, with or without `--with-api-key` (how Codex
signs in is N1's question, not the launcher's; its three hidden flags in the
table above are a different matter); `logout`, `exec`/`e`, `review`,
`resume`, `fork`, `sandbox`, `doctor`, `completion`, `queue`; and the listing
forms `features list`, `mcp list`, `mcp get`, `plugin list`,
`plugin marketplace list`.

**That list is not everything that passes (C4).** The launcher refuses by
word, so a subcommand in no refused set goes through. `agents`, `app`,
`archive`, `unarchive`, `delete`, `debug`, `migrate-rollouts` and
`migrate-nfs-db` exist at the tag (source), and nobody has ruled on them. Six
were put through the launcher and all passed: `agents`, `app`, `archive`,
`delete --force <uuid>`, `debug clear-memories`, `migrate-nfs-db` (ran). Step
1.5 closes this (7.3, check 2). Decided on 2026-12-06 (N15): `archive`,
`unarchive` and `delete` pass; `app`, `debug`, `migrate-nfs-db`,
`migrate-rollouts` and `agents` are refused; each placement is still to be
confirmed against the source at the 1.5 gate. The enum itself I have now
seen verbatim: it has 31 variants at `rust-v0.172.0`, and every one is in a
refused set, in the let-through list above, among these eight, or is the
hidden `execpolicy`. `app` is compiled only for macOS and Windows, so help
on Linux does not show it (source, verbatim: `codex-rs/cli/src/main.rs`).

**`mcp logout` passes today.** The review's list of `mcp` verbs to refuse was
`add`, `remove`, `login`, and the test suite asserts `mcp logout <name>`
launches. Decided on 2026-12-06 (N9): refused. Step 1.5 adds `logout` to the
`mcp` entry of `REFUSED_VERBS` and changes that test.

`KNOWN_FLAGS` holds the 0.172.0 flags **the engineer let through. No review
ruled on its members** (C2); the review accepted only that nothing reads the
set at run time. It is `--config`, `--profile`, `--cd`, `--model`, `--image`,
`--oss`, `--local-provider`, `--ask-for-approval`, `--worktree`,
`--strict-config`, `--no-alt-screen`, `--no-daemon`, `--skip-git-repo-check`,
`--ephemeral`, `--json`, `--experimental-json`, `--color`,
`--output-last-message`, `--output-schema`, `--thread-source`, `--last`,
`--all`, `--help`, `--version`. It exists so that step 1.5 can tell a flag
nobody listed from one that was (7.3), and 1.5 is where each member is judged.

**Three of them pass today and should not (review, C2).** Decided on
2026-12-06 (N13): refused. They move to `UNJUDGED_FLAGS`, which refuses
them, in the 1.5 launcher change:

- `--oss` ("Use open-source provider") and `--local-provider` (picks lmstudio
  or ollama) (source). They send requests to another provider, while
  `-c model_provider=...` and `-c oss_provider=...` are refused (ran).
- `--worktree` ("Run the session in a new managed Git worktree") (source).
  Codex itself would write `.git` outside `crew`, and check 7 looks at the
  working directory, not at where the session will run.

**The probe record.**
`~/.local/state/codex-launch/probes/<binary sha256>-<config sha256>.json`:

```
{"schema": 1, "result": "pass", "binary_sha256": "<64 hex>", "config_sha256": "<64 hex>", ...}
```

Those four keys are required and must agree with the file's name; a writer may
add others and the launcher ignores them. `codex --launcher-probe-key`, alone
on the command line, prints `binary`, `binary_sha256`, `config_sha256` and
`record` (the path) as JSON and starts nothing, so the writer never recomputes
a hash. It exits 126 with no binary, or with a `config.toml` that does not
parse. With no `config.toml` at all it answers, and the key is then the hash
of an empty configuration (ran); the self-test has to treat that case as a
failure itself (7.3). That is the record as built; step 1.5 changes it
("Following versions", at the end of this section).

- **Binary hash:** of the real binary's bytes, symlinks resolved. Cached in
  `~/.local/state/codex-launch/binary-hash.json` against path, size, mtime,
  ctime and inode (ctime because a file rewritten in place can have its mtime
  put back). A cache that cannot be written is ignored.
- **Config digest covers:** `config.toml`, parsed, without `[projects]`, as
  canonical JSON, so a new trust entry or a reordered file does not change it;
  byte for byte, every other top-level `*.toml` under `$CODEX_HOME` (profiles,
  and `managed_config.toml` or `requirements.toml` should a version read them
  there); any top-level `hooks.*` file; every `rules/*.rules` except
  `default.rules`. From step 1.5 also `app-server-daemon/settings.json`,
  byte for byte, with a missing file digested as missing and not as empty
  (the review of step 1.4; 7.2).

**What the digest does not cover, and what answers for each:**

| Not in the digest | Covered by |
|---|---|
| `[projects]` in `config.toml`, the whole table | Check 7 reads `trust_level` on every start. Nothing in the launcher reads an entry's other keys, so one planted there is invisible to it (ran). Covered by the modify template, which drops them, and by the self-test, which fails on them (7.2; 7.3, check 15) |
| `rules/default.rules` | Check 6, on every start |
| `AGENTS.md`, `reference/` | `chezmoi verify` in the self-test (3.8). Instructions, not enforcement |
| The scripts a hook runs | Step 1.5: hooks off, or every script hashed (7.3) |
| Plugin and marketplace state outside `config.toml` | Step 1.5: fail on any chezmoi does not manage (7.3) |
| Wherever `enable-remote-control` keeps its setting | Step 1.5 finds it, asserts it is off and adds the file to the digest (7.3) |
| Other directories under `$CODEX_HOME`: `agents/` (native subagents), `skills/`, `prompts/`; `AGENTS.override.md` | Step 1.5: fail on a file there that chezmoi does not manage (7.3, check 13) |
| `/etc/codex` | Step 1.5: fail when it holds any file (7.3, check 7; review, recommended) |
| `auth.json`, `sessions/`, `history.jsonl` | Nothing, on purpose: state, not configuration |

Anything Codex itself writes into `config.toml` outside `[projects]` changes
the digest, and the next start is refused. That is the wanted result for
`features enable` or `mcp add` run against the real binary. It would be a
nuisance if an ordinary session writes there too (V26).

**Not built yet:** recording `{pid, start time, profile, directory}` for 3.4
point 6 is step 2.1. `crew`'s supervisor will start Codex through the launcher,
with the environment 3.4 describes.

**It is not a boundary.** Running the real binary by its path skips it, and
whoever can write the state directory can write a record. An agent that runs
the binary directly starts a nested Codex inside its own sandbox, with no
network. `bin/codex-exec-server` is installed beside the binary and is outside
the launcher too. It guards against accidents: an upgrade, a stray flag, a
pulled `.codex/`, an "always allow" answered in a hurry. Zed's `codex-acp` does
not go through it, and neither does a `PATH` that lacks `~/.local/bin`, such as
an IDE's.

**Following versions: the lists are not tied to a version, the record is
tied to the lists (revision 5).** Revision 4 had the launcher's lists read
from one version's source and planned a constant naming that version, with
the self-test failing on any other (old check 14). That cannot follow a
moving version. What replaces it:

- **The lists are cumulative.** A word stays refused whether or not the
  running version still has it, and a ruling only ever adds a word or moves
  one between sets. That is enforced, not only said: the launcher's refused
  sets, its `-c` allowlist and its environment exceptions are held equal to
  a floor file by a test, and the floor is a gate trigger (6.2, rule 6;
  review of revision 5, A3). Nothing in the launcher asks which version it
  is starting.
- **What ties a binary to the lists is the probe record.** The record says:
  the visible surface of *this binary* was compared with *these lists*, under
  *this configuration*, and every probe passed. So the record gains a fifth
  required key, and `schema` becomes 2:

  ```
  {"schema": 2, "result": "pass", "binary_sha256": "<64 hex>",
   "config_sha256": "<64 hex>", "surface_sha256": "<64 hex>", ...}
  ```

  `surface_sha256` is the launcher's own digest of everything a ruling can
  change: `REFUSED_FLAGS`, `KNOWN_FLAGS`, `UNJUDGED_FLAGS`, the three
  subcommand sets, `REFUSED_VERBS` and the allowed verbs, the judged approval
  values, which known flags take a value, `JUDGED_FEATURES_ON`, the `-c` key
  list, the environment sets, `JUDGED_HELP`, `MANAGED_KEY_VERSIONS` and the
  flags the launcher adds to a start itself, as canonical JSON, **plus the
  SHA-256 of the deployed checker file**, `~/.local/bin/codex-selftest`.
  The first draft had a check-suite number there, bumped by hand; the
  reviewer of revision 5 recommended the file's hash instead, and it is
  better: a number that someone forgets to bump leaves records standing
  that an older, weaker checker wrote, and a hash cannot be forgotten. Any
  change to the checker makes every record stale, and the apply that
  deploys it runs it. The launcher reads one more small file at each start
  to compute it; a checker that is missing or unreadable is a refusal. The
  launcher computes the digest at start and refuses a record that carries
  another. The file name stays `<binary>-<config>.json`.
- **So a ruling makes every record stale**, and the same apply that deploys
  the changed launcher runs the checker again on `current`, which takes
  seconds. Between a ruling and that check Codex does not start; that is one
  apply.
- **`codex --launcher-probe-key [<binary>]`** prints `surface_sha256` too,
  and takes an optional path: the binary to answer for instead of the one
  the launcher would run. It must resolve to `bin/codex` in a directory
  under `~/.local/share/codex/`; anything else exits 126. This is how the
  checker gets the key for a release that is not `current` yet (6.2).
- **`codex --launcher-status`**, alone on the command line, starts nothing
  and prints: the version and hash `current` runs, whether its record is
  good, any newer version that is held or failed and each finding against
  it, and the version the hidden items were last read at (7.4). It reads
  `~/.local/state/codex-launch/held/`.
- **Two constants are information, not checks:** `JUDGED_THROUGH`, the
  newest version a ruling has covered, and `SOURCE_READ`, the tag and files
  the hidden items were last read from. The record copies both. Neither
  stops a start: what stops a start is a missing record.
- **A held upgrade is not announced at every start on Linux.** The launcher
  still passes the arguments on untouched and prints nothing when it starts
  Codex. The one line comes from the installer at each apply, and
  `--launcher-status` has the detail. On macOS under the cask there is no
  older version to start, so there the launcher's refusal is the one line.

**What the review of step 1.4 adds to the launcher, at step 1.5.** The
findings are in 7.2, item 3a, with their evidence (the review's reading of
the source at `rust-v0.172.0`; nothing run). Four changes are the review's
requirements; the fifth is my proposal and is marked.

1. **Every start gets `--no-daemon`.** A plain start otherwise attaches to
   any daemon answering on the default socket, and that daemon runs with the
   configuration it was started with, not the one the launcher just
   digested. This ends "passes the arguments on untouched": the launcher
   now adds one fixed flag of its own and nothing else. **It is a root
   flag, and it goes in root position**: directly after the program name,
   before the first of the user's arguments, whatever they are
   (`codex --no-daemon resume --last`). It is defined on the interactive
   command's arguments (`tui/src/cli.rs`; source, verbatim), which are the
   root command's, and `resume` and `fork` inherit it (the reviewer of
   revision 5, source). Placed there the launcher does not need to know
   which subcommand follows. What nobody has established is whether every
   form accepts a root `--no-daemon` it has no use for (`exec`, `review`,
   `features list`, `login`), and whether `exec` and `review` can attach to
   a daemon at all. So **the checker runs each form the launcher lets
   through with the flag in root position and requires that it is
   accepted**; a form that rejects it is a `FAIL`, and the answer then is
   a short list in the launcher of the first words after which the flag
   is left out, each one read in the source for whether it can attach.
   The launcher does not lean on the other forms the review lists as not
   attaching (`--profile`, `--oss`, `--strict-config`).
2. **`agents` stays refused**, now with its reason: it starts the daemon
   whatever `features.daemon_auto_start` says. N15 had it refused "until the
   daemon question is answered"; this is the answer.
3. **A `HOME` that is not the account's home is refused.** The launcher
   checks its files under a home directory rendered at apply time, but Codex
   expands the `~/` keys of the deny tables, and finds `~/.codex` itself,
   from `HOME` in its environment. Started with another `HOME`, the denies
   would point at an empty directory and the real `~/.ssh` would be
   readable. So `HOME` must be set, and must resolve to the rendered home
   and to the home the password database gives for the user. The same goes
   into the environment the checker builds for its probes.
4. **`~/.codex/app-server-daemon/settings.json` is in the digest**, byte for
   byte. If a server has run and rewritten it (7.2), the digest no longer
   matches and the launcher refuses, which is the right answer to "a daemon
   ran": the next apply puts the file back and the checker looks for the
   daemon (7.3, check 21).
5. **Proposed by me and not adopted: `--strict-config` on every start.**
   The first draft of this revision proposed it, to turn an ignored key
   into a refusal at each start. The reviewer of revision 5 said no, for
   three reasons, and I agree with each:
   - **It adds nothing the record does not already give.** The probe
     record is keyed to the binary and to the configuration, so check 19
     runs again whenever either changes, and between two checks neither
     has changed.
   - **The launcher would have to know the subcommand.** The flag is
     rejected as a root flag for `features`, `sandbox`, `mcp`, `plugin`,
     `login` and others (7.3, check 19), so adding it blindly breaks those
     and adding it selectively means parsing Codex's grammar in the
     launcher.
   - **It collides with A7.** One managed file serves machines on
     different versions, and a key the older one is expected not to know
     would stop every start there. The checker can take such a key out of
     a temporary copy before it asks; the launcher starts the real thing.

#### 6.3.1 The allowlist launcher (N19): designed, pending Cramer's answer

**Status: pending. N19 is open and Cramer is being asked.** The reviewer of
revision 5 recommends yes, decided before step 1.5 is built, and so do I.
If he says yes, step 1.5 builds this section. If he says no, step 1.5
builds the denylist as described everywhere else in 6.3 and 7.3, and
`latest` then needs the distance limit of N20 (B7). Nothing in this
subsection is in force until he answers.

**Why.** The launcher as built is a denylist: a word in no set passes.
Following versions makes that weaker, because the lists were judged for an
older binary than the one running, and the only thing between a new flag
and Codex is the checker noticing it in help and holding the upgrade.
`--cloud` is the example: it passes the launcher as built, on the version
the Mac has today. A hidden flag is worse: help never shows it, so nothing
holds, and it passes until a ruling reads the source. An allowlist refuses
both when they are typed.

**What is allowed: one table, `ALLOWED`, by command path.** A path is the
words that select a command: empty for a bare `codex`, `exec`,
`mcp list`, `plugin marketplace list`. For each path the table holds:

| Field | Holds | Example |
|---|---|---|
| `flags` | Each long flag help shows for that path that a ruling has judged, with its **arity**: `0` (takes no value) or `1` (takes exactly one) | `""`: `--model` 1, `--no-alt-screen` 0. `exec`: `--json` 0, `--output-last-message` 1 |
| `shorts` | Each judged short flag and the long flag it stands for | `-m` for `--model`, `-c` for `--config`, `-C` for `--cd` |
| `subcommands` | The judged words that lead to a deeper path, the verbs included | `""`: `exec`, `e`, `resume`, `mcp`. `mcp`: `list`, `get` |
| `words` | Judged literal arguments, where a command takes one of a fixed set | `completion`: `bash`, `zsh`, `fish` |

Three more lists are allowlists already and stay as they are: the `-c`
keys, the judged values of `--ask-for-approval`, and the environment
exceptions. The paths at step 1.5 are the commands 6.3 lets through today
(a bare start, `exec`/`e`, `review`, `resume`, `fork`, `login` and
`login status`, `logout`, `sandbox`, `doctor`, `completion`, `queue`,
`archive`, `unarchive`, `delete`, `features list`, `mcp list`, `mcp get`,
`plugin list`, `plugin marketplace list`), each with the flags its own
`--help` shows. A flag is judged per path: `--profile` under `exec` and
under `sandbox` are two entries with two reasons.

**A flag is on the table only if its extent on the command line is
certain.** That is what arity is for, and it excludes two kinds:

- **A flag that takes a varying number of values.** `--image` on the
  interactive command is `num_args = 1..` (source, verbatim:
  `utils/cli/src/shared_options.rs`): `codex --image a.png resume` hands
  `resume` to `--image`. The launcher cannot know where its values end, so
  it is **not on the table at step 1.5**. It can be added in the attached
  form only (`--image=a.png`) once a probe shows that the attached form
  takes that one value and nothing after it (V39).
- **A flag whose value is optional.** The same rule.

**How the launcher reads a command line, knowing only the table.** It
walks the tokens left to right with a current path, starting at the empty
one, and stops at the first bare `--`:

1. **`--`**: stop. Nothing after it is read, as today.
2. **A token beginning `--`**: split at the first `=`. The name must be in
   `flags` for the current path. Arity 0: an `=` part refuses. Arity 1:
   the value is the `=` part, or else the next token, which must exist and
   must not begin with `-` (so `--model --` and `--model --sandbox` refuse
   here, and V28's question does not arise). **A detached value that
   equals a command word refuses** (re-review of revision 5, R1): when the
   value is the next token and that token is a subcommand, an alias or a
   verb anywhere in `ALLOWED`, or any word in `REFUSED_REASONS`, the
   launcher refuses with
   `codex: refused: --profile cloud. "cloud" is a command word; write --profile=cloud.`
   The first draft of this walk said a value is not read as a word, so
   `--profile cloud` passed, and it was safe only for as long as the
   launcher's arity for `--profile` matched the binary's: with the two out
   of step, Codex would have run `cloud`. The denylist refuses a refused
   word in any position, a flag's value included, and this keeps that
   cushion. The attached form cannot be misread by either side, so it is
   the way to pass such a value. Beyond that, a value is not read, except
   where the launcher already checks values: the `-c` key, the approval
   value, and `--cd`, which the project check uses.
3. **A token beginning `-`, other than `-` alone**: its second character
   must be in `shorts`; then as the long flag, with the value attached
   (`-mVALUE`, `-m=VALUE`) or next, and a detached value that equals a
   command word refuses as in rule 2 (`-p cloud`; write `-p=cloud`).
   Anything else refuses, bundles included. Check 4 of 7.3 already holds that no short flag but `-h` and
   `-V` takes no value.
4. **A bare token that is in `subcommands` for the current path**, when no
   argument has been seen at this path yet: the path becomes one word
   longer.
5. **A bare token that is in `words`**: passes.
6. **Any other bare token that is word-like**, meaning it is made only of
   letters, digits, `-` and `_`: refuses. It could be a subcommand, an
   alias or a verb this version has and nobody has judged, and the
   launcher cannot tell a one-word prompt from one. The exception is a
   token shaped like a session id (8-4-4-4-12 hexadecimal), which passes.
7. **Any other bare token**, one with a space, a `/`, a `.` or any other
   character a command name does not have, and `-` alone: an argument. It
   passes, and from here on at this path rule 4 no longer applies and a
   word-like token refuses, known or not, so that the launcher and Codex
   cannot disagree about where the command words ended.

**Build notes for the walk** (re-review of revision 5; notes for the
engineer, not conditions of the review):

- **"Word-like" means ASCII**: the letters `A` to `Z` and `a` to `z`, the
  digits, `-` and `_`. A token with any other character, a non-ASCII
  letter included, is an argument under rule 7.
- **An empty token** (`codex ""`) is an argument under rule 7: it cannot
  be a command word. As the detached value of a flag it is a value like
  any other. As the name of a flag (`--=x`) it refuses, since no flag has
  an empty name.
- **The launcher does not add `--no-daemon` when the user typed it.** If
  the walk read `--no-daemon` in root position, the line is passed on as
  typed and the flag is not inserted a second time: clap may reject a
  flag given twice (inferred, not run).

What that means in use: `codex "fix the login test"`, `codex exec -C src
"run the tests"`, `codex resume --last` and
`codex resume 0199f2aa-...` work as today. A one-word prompt or a name goes
after `--`: `codex -- refactor`, `codex mcp get -- github`,
`codex sandbox --permission-profile envious-read -- ls -la`. The launcher
never reorders or rewrites what it passes on, apart from its own
`--no-daemon` in root position.

**What happens to a word it does not know: refused, exit 126, one line.**
The line says which of three cases it is, because they need different
things from him:

- `codex: refused: --cloud. Not allowed: it opens the session on Codex Cloud.`
  A word a ruling has refused. The launcher keeps `REFUSED_REASONS`, the
  refused sets of today with a reason each, only to say this; nothing is
  let through or stopped by it.
- `codex: refused: --title. This Codex version has it and nobody has judged it yet (codex --launcher-status).`
  A word the checker saw in this binary's help that is on neither list.
- `codex: refused: refactor. Not a command the launcher knows. If it is a prompt or a name, put it after --.`
  Everything else, hidden words included.

**The table is cumulative, the binary is not, so the launcher allows
"judged and present".** One table serves a Mac on one version and Linux on
another. A word judged for 0.174 that 0.172 does not have must not be
allowed on 0.172: there the same token would be read by Codex as something
else, a prompt where the launcher saw a subcommand, and the flags after it
would be judged under the wrong path. So the checker writes into the probe
record what it found: `present`, the list of (path, word, arity) entries
of the table that this binary's help shows, with that arity. The launcher
allows an entry only when it is in its own table **and** in the record's
`present`. The record is already what the launcher trusts for this binary,
keyed to its hash, so no version number is asked of anyone and none is
compared. A flag whose arity differs between two versions is two entries,
judged separately, and each binary's record names its own.

**`surface_sha256`** covers `ALLOWED`, the three value lists,
`REFUSED_REASONS`, the environment sets, `JUDGED_HELP`,
`MANAGED_KEY_VERSIONS`, `JUDGED_FEATURES_ON`, the launcher's own added
flags and the checker's hash, as before. The record's required keys become
six: the five of the denylist design and `present`.

**What the checker does differently, and what stops holding upgrades.**
With the denylist, a new flag has to hold the upgrade, because otherwise
it passes. With the allowlist it is refused when typed, so it does not
have to:

| Finding on a new binary | Denylist (7.3 as written) | Allowlist |
|---|---|---|
| A new flag, subcommand, verb or alias in help | `HELD` | A notice. Refused when typed, until judged |
| A new approval value | `HELD` | A notice; the value list was always an allowlist |
| A judged flag whose arity changed | `HELD` | A notice. The entry with the new arity is not judged, so the flag drops out of `present` and is refused |
| A judged word help no longer shows | A notice | A notice; it drops out of `present` |
| A judged word whose help text changed (A4) | `HELD` | `HELD`, the same |
| A feature that is on and not judged; a managed feature not reported; the managed configuration rejected (checks 18, 19) | `HELD` | `HELD`, the same |
| A hidden flag, subcommand or alias | Not seen; passes until a ruling reads the source | Refused when typed. Still read at each ruling, for what it shows about the release, not because it passes |
| Sandbox probes, rule table, daemon traces | `FAIL` | `FAIL`, the same |

So flags stop holding releases and features still do; by the two releases
looked at (7.4) that is fewer holds, not none. Two assumptions carry more
weight than before and stay as probes: that after a bare `--` a command
name or a flag is taken as an argument (V32), which both variants rest on;
and that the checker reads arity from help correctly, where a line it
cannot parse is a `FAIL`.

**The floor file of 6.2, rule 6, in each variant.** The same file,
`tests/golden/codex/launcher-floor.json`, the same test for equality, two
halves:

| Half | Denylist | Allowlist |
|---|---|---|
| **Refuses**: a line removed lets something pass | Every refused and unjudged flag, subcommand and verb; the refused environment names and prefix | The refused environment names and prefix, and the words of `REFUSED_REASONS`. That list no longer decides whether a command word passes, but since R1 it decides, with `ALLOWED`, which detached flag values refuse, so a word removed from it lets one through |
| **Passes**: a line added lets something pass | The `-c` keys, the environment exceptions, `JUDGED_FEATURES_ON`, `MANAGED_KEY_VERSIONS`, the judged approval values and `JUDGED_HELP` (R2) | The same, **plus the whole of `ALLOWED`**: this half is now a ceiling on everything the launcher will pass |

In the denylist variant the dangerous change is a deletion, which is easy
to miss in a long diff. In the allowlist variant every change that lets
something pass is an added line in one file, and the first line of the
ruling has to name it (rule 4).

**What step 1.5 builds differently if the answer is yes.**

- `refused_argument()` is replaced by the walk above. It is the core of a
  launcher that has been reviewed twice, so this is a rewrite of reviewed
  code and the 1.5 gate reads it as new.
- `ALLOWED` and `REFUSED_REASONS` replace `KNOWN_FLAGS`, `UNJUDGED_FLAGS`,
  `KNOWN_SUBCOMMANDS`, `UNJUDGED_SUBCOMMANDS`, `REFUSED_FLAGS`,
  `REFUSED_SUBCOMMANDS`, `REFUSED_VERBS` and the `-s` rule. Judging each
  member of `KNOWN_FLAGS`, which 1.5 owes anyway (C2), is done per path,
  and reaches the flags no set has today: `review`'s `--uncommitted`,
  `--base`, `--commit`, `--title`; `login`'s `--with-api-key`,
  `--with-access-token`, `--device-auth`.
- The decisions of 2026-12-06 read the same: what N9, N13 and N15 refuse
  is left off the table and given a reason; `archive`, `unarchive` and
  `delete` are paths on it. `help` and `execpolicy` are not on it: `--help`
  is a flag on every path, and the checker runs `execpolicy` on the binary
  directly.
- The checker builds `present` from each path's help and writes it into
  the record; checks 1, 2, 3 and 6 report notices where the table above
  says so.
- The floor file has the allowlist's two halves.
- 1.2's tests that launch with a bare one-word argument change to the
  `--` form, and new ones cover each rule of the walk, each of the three
  messages, an entry that is judged and not present, and an entry present
  and not judged.
- Probe V39 for the attached form of a varying-arity flag; until it is
  answered `--image` is refused, which is a loss of function to say in the
  PR.

**What it does not do.** It does not judge a word's argument, beyond the
three value lists. It does not see a judged word that changes meaning with
the same help text. It does not cover the environment, which stays a
refusal list, or anything started without the launcher ("It is not a
boundary", above). And it costs him the habit of a bare one-word prompt.

**If he says no**, the denylist stands as described in the rest of 6.3 and
in 7.3, with A3's floor and A4's hold, and step 1.7 additionally needs the
checker to hold any version more than two minor versions past
`SOURCE_READ` (N20, B7).

### 6.4 What is cheap to change later, and what is not

- **Cheap:** any rule, the secret list, the environment allowlist, effort
  levels, D4, the retention period, `min_age_days`, the config-key allowlist,
  the push-owner list, adding a role. A word in one of the launcher's refusal
  sets is a small edit that goes through the gate. What the digest covers is
  cheap too: a change only means every machine runs the self-test again.
- **Cheap once step 1.7 is built:** `latest` to `hold` and back, `version`,
  `skip`, `check_interval_hours`. Each is one value in `packages.yaml`,
  through the gate. Where the launcher's lists live is cheap too: they are
  constants in the launcher today, and moving them to a data file changes
  nothing a record depends on, since the record names their digest and not
  their location.
- **Not one line:** building `latest` (step 1.7), and a new `cosign` pin,
  which needs Cramer's own check.
- **Expensive:** the partial layout once the Claude files render from it; the
  role ids (they are in branch names and profile file names); the `crew` verb
  names and the layout under `.git/crew/`; `priv_git()`'s contract, once verbs
  depend on it; the probe record's file name and its required keys (four as
  built, five from step 1.5, six if the launcher becomes an allowlist),
  which the launcher and the checker both depend on; the layout of the
  floor file, once rulings are reviewed by its diff; and the checker's contract with the installer, `--binary <path>` and
  the three exit statuses (7.3), once step 1.7 is built on it.
- **A template error fails closed:** `chezmoi apply` stops at that file and the
  previous `~/.codex/config.toml` stays.

## 7. Build plan for craft-engineer

**Gates.** Steps 1.3 (Claude permissions), 1.4 (config, profiles, rules), 1.5
(the checker and the launcher changes it brings), 1.7 (`latest` mode), 1.8 if
it is built, 2.1 (`crew` privileged core) and 3.5 (the push path) each go
through the gate as code. So does **any change to `packages.codex`,
`packages.cosign`, `.chezmoidata/agent-secrets.yaml`, anything under
`.chezmoitemplates/agent-secrets/`, `.chezmoitemplates/codex/` or
`private_dot_codex/`, `tests/golden/claude/settings-deny-floor.json` or
anything under `tests/golden/codex/`, which holds the launcher's floor
file and the judged help texts (6.2, rule 6)**, every ruling (7.4), and any
change to the launcher, the checker, the installer, or the file the
launcher's lists live in if they move out of it (6.2, rules 3 and 5). The
trust anchor
(`packages.cosign.verified_sha256`, `packages.codex.signing.*`,
`macos_team_id`, and `packages.codex.verified_sha256` while it exists) is
filled only by a commit of Cramer's own (6.2). Step 1.2 is built and tested
against synthetic releases only; nothing real installs until he has vouched
for a version by hand (as built) or for the `cosign` pin (step 1.7). The probe
lists in section 9 gate regulated use, phase 2 and phase 3, and **step 1.6's
R-list results go back to `security-reviewer` before any use on a regulated
repo**. Nothing here needs infrastructure resources.

**Merge order for phase 1. Step 1.2 merges only together with step 1.5.** The
launcher alone refuses every start, because nothing else writes a probe
record: on macOS it would sit in front of a working cask install and take
`codex` away. Step 1.5 probes the configuration step 1.4 ships, and 1.4
renders its deny tables from 1.3's list, so the build order is 1.3, 1.4, 1.5,
and the 1.2 branch is integrated in the same PR as 1.5. Steps 1.3 and 1.4 can
merge ahead of that pair or with it. The PR that carries 1.2 tells Cramer three
things: the next apply on Linux runs `sudo apt install bubblewrap`; the
installer prints one line on every apply while the pin is unverified; and on
macOS `codex` will not start after the merge until the checker has passed
there, which needs `macos_team_id` pinned by him first (V24) and, under N11
as decided, a cask version with nothing unjudged in it (the way back is the
rollback in 6.1). The cask is at 0.174.0 on 2026-12-06, which has such items
(6.2), so either step 1.5's rulings cover the cask's version as it stands at
the 1.5 gate, which is what I recommend, or the PR says the Mac is without
Codex until a ruling does.

**What revision 5 adds to the order.** Step 1.7 (`latest`) is built after 1.5
and needs these first: the checker of 1.5 on `main`; the V30 probes
answered; V31 answered so that a renamed managed key is caught, or the
reviewed fallback for it (7.3, check 19), since the review of step 1.4
found that Codex ignores keys it does not know; the group B changes of the
review of revision 5, which are in 6.2 and 7.3 as text and have to be in
the code (B1 to B6); either the allowlist launcher or the distance limit
(B7; section 8); a primary source for `cosign`'s own release identity
(B3); and Cramer's own commit with the `cosign` pin vouched and the
signer's identity filled in. Its installer work can start in parallel with
1.5, against the checker's contract (`--binary <path>`; exit 0, 3 or 1) and
a stand-in checker. Step 1.8 (macOS) is optional and comes after 1.7, whose
activation code it reuses.

### Phase 1: one safe agent, no `allow` rule at all

Plain `codex` is read-only; `codex -p solo` writes in its directory. `crew` is
not touched. Commits are raw git commands that Cramer approves at the prompt,
with the hooks he would get committing himself.

| Step | Work | Done when |
|---|---|---|
| 1.1 **on `main`** | Rule partials; `CLAUDE.md` to `CLAUDE.md.tmpl`; the Claude self-test's hash line follows | `tests/agent-rules-test.py`: rendered `CLAUDE.md` equals the golden file byte for byte |
| 1.2 **built, not merged** (`agent/craft-engineer/codex-install-launcher`, 84e700b) | `bubblewrap`, the `cosign` pin, `packages.codex` in `hold` mode with `verified_sha256`, the install script, the launcher | `tests/codex-install-test.py`, synthetic releases on a local server, 369 checks passing at 84e700b. Installer: holds while unverified, installs, repeats, upgrades, refuses hostile archives, offline, the AppArmor advice (6.2). Launcher: probes, digest tracking, `bwrap`, flags, variables, project, rules (6.3). **Not built:** the `latest`-mode cases of revision 3 (bad signature, missing bundle, missing `cosign`, a release 3 days old, a prerelease, a replaced asset) wait for `latest`; the probe run and the record are step 1.5. Merges with 1.5 |
| 1.3 **on `main`** (08b33e7) | `agent-secrets.yaml`; `settings.json` as a template rendering the `Read(...)` denies from it; the two `.git/crew` `Edit` denies | 7.1. The `//**/` follow-up is being built separately |
| 1.4 **built, reviewed, being amended** (`agent/craft-engineer/codex-managed-config`, 29e5d15 when read) | `AGENTS.md.tmpl`, managed config, modify template, three permission profiles, `solo` profile, rules; the daemon's settings file; repo `AGENTS.md` layout entry; `docs` in `.chezmoiignore` (N6) | 7.2. Gate. The `latest` change asks nothing new of it; its review's findings are in 7.2 and its open item is N21. The two lines owed to its files (A5's `read` extra; N21's line) are a follow-up branch through the gate, not a condition on applying it ("Next task", below) |
| 1.5 | The checker (`codex-selftest`) and the after-script that runs it; the launcher changes it brings, including the record's fifth key, `--launcher-probe-key <binary>` and `--launcher-status`; the decisions of 2026-12-06 (N9, N12 to N15); what the review of step 1.4 requires (`--no-daemon`, `agents` and another `HOME` refused, the daemon's settings file in the digest, checks 21 to 23, probes V35 to V38); the gate rules in repo `AGENTS.md`; `make test`, `make codex-selftest`, `make codex-prune`; the launcher's floor file and its test (6.2, rule 6). **Whether the launcher's argument check is the denylist or the allowlist of 6.3.1 waits on N19, which is answered before this step starts.** The installer stays `hold`, as built, with one change: a refusal is recorded and reported by `selftest-codex` after `current` has been checked, and no longer stops the apply before it (A6) | 7.3 and 7.4. Gate, which is also the whole-branch code review of 1.2 that 84e700b has not had. Merges with 1.2 |
| 1.6 | Probes on a logged-in machine, scratch repos, synthetic data: the regulated-use list and the phase-2 list (section 9); results appended here | Every probe answered. The R-list results go to `security-reviewer` before any regulated-repo use. A failure returns to design; V13's fallback returns to review. V30 is what step 1.7 waits for |
| 1.7 (revision 5) | `latest` mode in the installer, Linux: discovery from the tag list, the installer's own `cosign` held to its pin, verification, the age from the bundle, the pre-switch check, `current` moved only on a pass, held and failed results remembered, the one-line messages; `hold` on the same path; `packages.codex` gains `min_age_days`, `check_interval_hours`, `skip` and `signing.repository`, loses `sha256` and `verified_sha256`, and its default mode becomes `latest`; the `packages.yaml` comments corrected; `make codex-update` | 6.2. `tests/codex-install-test.py`, synthetic releases, a stand-in `cosign` and a stand-in checker, all offline: the cases revision 3 listed (bad signature, missing bundle, missing or unvouched `cosign`, a release 3 days old, a prerelease, a replaced asset) and the new ones (a `cosign` whose hash is not the pin; a tag list naming an older version; a release withdrawn after the tag list was read; a patch release that replaces the candidate; a bundle whose time differs before and after verification; a version in `skip`; a held version passed over and the next older one taken; a held version checked again without a download once the lists change; a pass that the launcher does not confirm, with `current` put back; nothing installed and the baseline taken first; an inherited `SIGSTORE_ROOT_FILE` or `TUF_ROOT` that does not reach `cosign`; API answers 403 and 429), and those the review of revision 5 adds (a certificate with another trigger; the tag lookup started inside a repository whose configuration rewrites the URL; every candidate-side failure leaving the installer at exit 0 with `last_attempt` written, and `selftest-codex` checking `current` before it reports; a failed candidate checked again from disk without a download; `skip` naming the installed version, with and without a kept install to go back to; the installed release withdrawn; one line in `installs.jsonl` per verification and per switch, and `make codex-prune` leaving the file alone). Then one real install on a machine of Cramer's, his to run. Gate |
| 1.8 (revision 5; optional, N18) | macOS: the installer adopts the cask's package into `~/.local/share/codex/` after the Team ID check and the delay, and the launcher runs `current` there as on Linux | 6.2. Tests with a stand-in Caskroom; V33 and a real run on his Mac. Gate |

Sections 7.1 to 7.4 are the specification for steps 1.3 to 1.5. Items marked
**(review)** are requirements from the security reviews of step 1.2; items
marked **(design)** are mine. **(review, C*n*)** is a required change from the
review of this revision at 59f0ccd, and **(review, recommended)** one it
recommended without making it a condition.

**How far each statement about Codex or the launcher has been checked.** The
labels are the reviewer's, and where one is given it is the limit of what is
known:

- **ran**: the launcher's own functions, executed from a copy of 84e700b.
- **read**: the code at 84e700b.
- **source**: Codex at tag `rust-v0.172.0`, read through a fetch tool that
  summarises, so not seen verbatim. A name or spelling with this label is
  confirmed in the source itself before it goes into the launcher.
- **inferred**: reasoning, not checked.

Two more, added in revision 5 for what I fetched myself on 2026-12-06:

- **source, verbatim**: a file at the named tag of `openai/codex` or
  `sigstore/cosign`, fetched whole from `raw.githubusercontent.com` and
  searched for the lines cited. Not summarised, and not read end to end. The
  counts taken from `features/src/lib.rs` come from a pattern match over its
  `FeatureSpec` entries, not from compiling it.
- **observed**: a response or a file as GitHub, Homebrew's API or a release
  served it on that day, read as returned. Nothing so labelled was verified
  cryptographically.

Nobody has run a Codex binary for this design, and nobody has run `cosign`
on a Codex release. Everything it says about Codex's behaviour is from
documentation, source or inference.

#### 7.1 Step 1.3: the shared secrets list

Built from 3.5 (the paths, the `tools:` tag, the derivation table) and the
shape in appendix A. It was built on
`agent/craft-engineer/agent-secrets-list` and is on `main` (08b33e7). What
building and reviewing it found is recorded here and in 3.5.

- `.chezmoidata/agent-secrets.yaml` holds every entry of 3.5.
- `dot_claude/settings.json` becomes `dot_claude/settings.json.tmpl`. Its
  `Read(...)` denies, 59 of them, render from the list through
  `.chezmoitemplates/agent-secrets/claude-read-denies`; the 15 it had each
  derive from an entry or are listed in one's `claude:`. It gains
  `Edit(//**/.git/crew/**)` and `Edit(**/.git/crew/**)` (3.8).
- `tests/agent-secrets-test.py`, both directions, joins `make test`. The Codex
  half of the first direction has nothing to read until 1.4 exists; it is
  written now and skips, by name, while `private_dot_codex/` is absent.
- `tests/golden/claude/settings-deny-floor.json` is the whole shipped deny
  list, and the test requires equality (3.5).
- **Follow-up before step 1.5, through the gate:** `//**/` spellings for the
  workspace globs on the Claude side, which are scoped to the session's tree
  today (3.5). `*.pem` and `*.key` are included: N16, decided 2026-12-06,
  with `*.pem` to be backed off if it proves noisy.
- It changes Claude's permissions: gate. From then on any change to
  `.chezmoidata/agent-secrets.yaml`, to the partial
  `.chezmoitemplates/agent-secrets/claude-read-denies` or to
  `tests/golden/claude/settings-deny-floor.json` is a gate trigger (6.2,
  rule 3; C9), applied by hand by the orchestrator until step 1.5 writes it
  down.

#### 7.2 Step 1.4: managed config and rules

**What ships, and nothing else (review).** The launcher's digest (6.3) must
describe chezmoi-managed state, so every file the digest covers is one chezmoi
wrote:

- `~/.codex/config.toml`, by the modify template: the managed keys, plus, for
  each `[projects]` entry in the file already there, **its `trust_level` and
  nothing else**, and only when the value is one the template knows
  (`trusted` and `untrusted` are the two in 1.2's fixtures; confirm the set
  against 0.172.0). Any other key in an entry is dropped, and so is an entry
  with an unknown value **(review, C1)**. The reason: the launcher's digest
  leaves out the whole `[projects]` table, so a key planted in an entry, such
  as `sandbox_mode`, does not change it (ran). Whether Codex honours any key
  there but `trust_level` is not verified. The template, and check 15 of 7.3,
  are what cover that gap.
- `~/.codex/solo.config.toml`, `~/.codex/rules/envious.rules`,
  `~/.codex/AGENTS.md`.
- **`~/.codex/app-server-daemon/settings.json`** (added by the engineer on
  step 1.4; its review required keeping it): the background server's own
  settings, with
  `updater.autoUpdateEnabled` and `remoteControlEnabled` both false. It is
  JSON, not part of `config.toml`, and a missing file means the updater is
  enabled (review of 1.4; source). It enters the launcher's digest, and the
  checker fails when it is missing or differs from the managed one (6.3;
  7.3, check 21). **The server rewrites this file when it runs**: it sets
  `remoteControlEnabled` and `featureOverrides` and keeps `updater` (review
  of 1.4; source). So a file that differs is also the sign that a server has
  run.
- No other top-level `*.toml`, no `hooks.*` file, no other rules file. The
  `engineer` and `reviewer` profiles and `reference/` are step 2.3.
- **What is already in `~/.codex` is refused, not removed** (review of 1.4).
  A `rules/default.rules`, an extra `*.toml` or a `hooks.*` file that was
  there before the first apply stays where it is: chezmoi does not delete
  it, and nothing here does. The checker fails on it (7.3, checks 7 and 16)
  and the launcher refuses on an unlisted `allow` (6.3), each naming the file,
  and Cramer removes it. Deleting files from his `~/.codex` unasked is not
  something an apply should do.

**The posture is set explicitly, not left to defaults (review):**

1. **No `sandbox_mode` in any layer**, and no `[sandbox_workspace_write]`.
2. **The update path is off:** `check_for_update_on_startup = false`. [S1]
   lists that key as of 2026-12-06, and it is in the schema released with
   0.172.0: "checks for Codex updates on startup and surfaces update
   prompts" (observed: `config-schema.json`). 1.4 was to **confirm that no
   update can run unattended** (C3), and an update path that can was to
   return to design. **It found one, and here it is** (item 3a). That key
   only switches off the prompt.
3. **The daemon (C3).** The question is wider than remote control. What was
   known when 1.4 started, all of it **source**:
   - `--no-daemon` is "Run without the shared background server, even if it
     is already running". So a plain start may attach to a server the
     launcher never checked.
   - `handle_app_exit` runs an update action after the TUI exits when the TUI
     returns `UpdateAction::Daemon`. What makes it return that is in
     `codex_tui`, unread.
   - Without `--remote-control`, the start-up mode is resolved from a
     persisted setting.
   - An environment variable disables remote control. Its name is not known;
     if it begins `CODEX_`, the launcher refuses it today.

   1.4 reads the source at the pinned tag and brings to its gate an answer
   that **covers all four points**: whether a start attaches to a running
   server, and what that server was started with; what triggers the daemon
   update action; where the start-up mode is kept and how it is held off; the
   variable's name, and whether the launcher has to let it through. The two
   acceptable shapes are the reviewer's: every start runs `--no-daemon`, or
   the persisted setting is chezmoi-managed with remote control off. Assumed
   until then: a config key, if 0.172.0 has one that keeps the daemon off;
   failing that the launcher adds `--no-daemon`, which changes its "arguments
   untouched" contract and so arrives as a launcher change in the 1.5 PR.

   **3a. What step 1.4 and its review found (added in revision 5).** These
   were passed to me as the review's findings and I have not seen its text.
   The label on each is the review's: **source** at `rust-v0.172.0`, with
   **nothing run on a binary**. Where I checked a point myself it says so.

   - **Codex can update itself with nobody asked, outside
     `check_for_update_on_startup`.** `features.daemon_auto_start` is on by
     default (review; and source, verbatim: `Stage::Stable`,
     `default_enabled: true` in `features/src/lib.rs`, at `rust-v0.172.0`
     and `rust-v0.174.0`). With it on, a plain interactive `codex` starts a
     detached app-server daemon and an updater, and the updater runs
     `https://chatgpt.com/codex/install.sh` five minutes after it starts and
     then every hour. The updater is gated on `updater.autoUpdateEnabled` in
     `$CODEX_HOME/app-server-daemon/settings.json`, and a missing file means
     enabled.
   - **`codex agents` starts the daemon whatever the feature says.**
   - **A plain start attaches to any daemon already answering on the default
     socket**, unless the start is one of the excluded forms: `--no-daemon`,
     `--profile`, `--oss`, `--strict-config`. **That daemon keeps the
     configuration it was started with: this is the engineer's claim, and
     the review lists it as not verified.** If it holds, the launcher can
     check the files, find them as managed, and start a session that is
     served by a process running an older or a different configuration, and
     the digest is defeated. The design treats it as true, since
     `--no-daemon` costs nothing if it is not.
   - **What 1.4 ships against it:** `features.daemon_auto_start = false` in
     the managed configuration, and the managed settings file above with
     `updater.autoUpdateEnabled: false` and `remoteControlEnabled: false`.
   - **What that leaves to step 1.5** (the review's requirements; 6.3 and
     7.3 carry them): the launcher adds `--no-daemon` and refuses `agents`;
     the settings file enters the digest; the checker fails when the file is
     missing or differs, when a daemon answers on the default socket, and
     when `~/.codex/packages/app-server-daemon` exists. By the comment in
     the configuration 1.4 built, that directory is where a plain start
     copies the binary to start the daemon from, so the daemon is not a
     binary the launcher hashed either.
   - **Not confirmed by the review, kept as unverified:** whether
     remote-control state is also kept in Codex's SQLite database, in which
     case the settings file is not the whole of it; and whether on Linux the
     `**` deny entries are resolved once, by a scan when a command starts,
     so that a file created or renamed after the scan is not covered (V36
     tests the consequence).

   **This is a second update channel, and it bears on 6.2 directly.** It
   fetches and runs OpenAI's installer script on a timer, with no signature
   check of ours, no delay and no pre-switch check; what that script would
   install, and where, I have not read (it edits shell profiles and writes
   an auto-update marker, by [S25]). It stays off under `hold` and under
   `latest` alike, and the checker treats any sign of it as a failure, not
   as something to rule on (7.3, check 21).
4. **`[features]`:** hooks off (nothing uses them in phase 1), memories off.
5. **`mcp_servers`:** only managed ones. Phase 1 manages none, so the table is
   absent.
6. **`web_search = "disabled"`**, the `shell_environment_policy` allowlist of
   3.5, and `cli_auth_credentials_store` never `auto`.

**Also absent from the managed files (design).** The keys the launcher refuses
on `-c` because they execute something or redirect requests have no business
in the files either: `notify`, `model_provider`, `model_providers`,
`oss_provider` (C2), `openai_base_url`, `chatgpt_base_url`, an `[otel]`
exporter, `[hooks]`,
`[plugins]`, `[marketplaces]`. `features.remote_plugin` is set false if
0.172.0 has it ([S1] lists it, on by default).

**The permission profiles** follow appendix A in two things it now states:
the network table and both deny tables are written out in each of the three
profiles and none is left to `extends`; and whether a filesystem key may be
rooted at `~` is verified before the gate (V29), not assumed.

**More that step 1.4 and its review established (added in revision 5).**
The same caveat as item 3a: the review's findings as passed to me, **source**
at `rust-v0.172.0`, nothing run on a binary.

| Finding | What it changes here |
|---|---|
| **`~` in a filesystem key is accepted**: `~` and `~/...`, not `~user`. V29 is answered yes from the source | The deny tables keep their `~/` keys. It must still be run (V29, V35). **The keys follow `HOME`**, so a start with another `HOME` has its denies pointing at another directory: the launcher refuses a `HOME` that is not the account's home (6.3) |
| **A profile can extend only `:read-only` and `:workspace`** | Appendix A already names only those two; the reason is now a fact about Codex and not only caution |
| **`:workspace` also makes `TMPDIR` and `/tmp` writable** | `envious-write` and `solo` write there too. Nothing in 3.5 assumed otherwise, but "writes in its directory" (phase 1) is not the whole truth, and the write probe of 7.3 expects it |
| **Pattern entries are deny-read only**, so renaming a denied file may make it readable under a profile that can write: `mv .env x && cat x` under `envious-write` (the review's inference, not run) | A run probe (V36). If it reads, the workspace globs protect a secret from an agent that only reads and not from one that can write in the same tree, and that returns to design |
| **`shell_environment_policy`: `inherit = "all"` with `include_only`, and `ignore_default_excludes = false`.** The appendix A draft had `inherit = "core"`, which keeps eleven names before `include_only` is read, so the kept list could not have been delivered | Appendix A corrected. What a command really sees is a run probe, with a sentinel exported from the login profile (V37) |
| **`allow_login_shell` defaults to true** (review; and observed: the 0.172.0 `config-schema.json`, "omitting `login` defaults to using a login shell"). A login shell runs his profile files again, inside the agent's command | An open decision with the conservative default, `false` (N21). The 1.4 files as I read them at 29e5d15 do not set it |
| **`commit_attribution` is not a key at 0.172.0** (review; and observed: absent from the 0.172.0 `config-schema.json`) | Removed from appendix A. V11 is answered. "No AI attribution" on the Codex side rests on the written rule, and from phase 2 on `crew` writing the commits (section 2) |
| **No configuration struct rejects unknown keys.** A key Codex does not know is ignored, **with a warning at start-up and nothing else**: "Codex is ignoring N unrecognized configuration settings" (`config/src/strict_config.rs`, `ignored_config_warning`; the reviewer's correction, in its review of this revision, to its own step 1.4 report, which said "silently") | A key renamed in a newer version **fails open**: the managed file still holds the old name, Codex runs with the default, and the only sign is that one line at start-up, which gives a count and no names. Under `latest` that is a setting switched off by an upgrade. 7.3, checks 18, 19 and 22 are the answer, and what they leave is in 7.4 |
| **`includeTemplate`, not `template`, in a modify template**: chezmoi 2.74.1 runs a modify template without the named templates of `.chezmoitemplates/` | The managed config is placed that way. Repo `AGENTS.md` says so on the 1.4 branch |
| **The `regulated: false` marker, in the Codex wording of the shared rules:** "You never decide this from the marker yourself: for you every repo is regulated unless I say otherwise in the session" (the 1.4 branch, `agent-rules/conventions.md`) | In phase 1 nothing on the Codex side runs the lookup the Claude orchestrator runs (`crew regulated` is step 3.3), and a session that read the marker itself could be told by a file in the repo that it is not regulated. Until 3.3, Cramer's word in the session is the only way a Codex session treats a repo as not regulated |

**Three notes for the 1.4 gate, carried from the last review (added in
revision 5).** They were passed to me as three phrases and I have not seen
the review's own text, so the phrase is the reviewer's and the gloss after
each is my reading. They are about how the paragraph above is held, not
about what ships:

1. **Each profile asserts its own network-off table.** The config test
   checks `[permissions.<p>.network] enabled = false` in each of the three
   profiles by name, not once and not through what a profile extends.
2. **The denies are rendered from the resolved home directory.** Where the
   template writes a home path out in full, which is every home entry if V29
   finds `~` is not accepted, it takes the path from the resolved home
   directory and not from a literal or an assumed prefix.
3. **The expected strings are derived from the list plus the home
   directory, not by stripping a prefix.** The test builds what it expects
   from each list entry and the home directory, and compares that with what
   was rendered. It does not take the rendered keys, cut a prefix off them
   and compare the rest with the list: that would pass a key rendered under
   the wrong directory.

**Done when** `tests/codex-config-test.py` passes, on the source tree, no
Codex needed: each profile's rendered deny tables equal the secrets list, and
`extends` names only a built-in base; every file parses; `approval_policy`
is `on-request` and the reviewer `user`; **no layer contains `sandbox_mode`**; no profile enables the
network; history, memories, hooks, analytics, feedback, web search and the
update check are off; **`features.daemon_auto_start` is false, and the
rendered `app-server-daemon/settings.json` has the updater and remote
control off and no other key**; the credential store is never `auto`; the environment
policy is an allowlist and names every always-dropped variable; none of the
keys in the paragraph above appears; the rendered `~/.codex` holds exactly the
files listed under "what ships"; the modify template keeps only the
`trust_level` of each `[projects]` entry from an empty, a normal and a hostile
input, the hostile one holding an entry with an extra key and one with an
unknown value (C1); every rule has a justification
and every non-`allow` rule a `match`; **an `allow` is accepted only when its
first token is the `crew` path and its verb is on the list in 5.4 (R6); in
phase 1 that list is empty**; the rendered `AGENTS.md` has the four shared
sections, no Claude-only tool names, is under 16 KiB and holds nothing shaped
like a key. Gate.

#### 7.3 Step 1.5: the self-test, built as a checker

**What revision 5 changes here, in one place.** The self-test of revision 4
could only check `current`, and it lived in a chezmoi script, which is not a
file on disk that anything else can run. To check a release before the
switch (6.2), the same checks have to run on a binary that is not `current`
yet, and the installer has to be able to start them. So:

| | Revision 4 | Revision 5 |
|---|---|---|
| Where the checks live | In `.chezmoiscripts/run_after_selftest-codex.py.tmpl` | In a deployed, read-only file, `~/.local/bin/codex-selftest`. The after-script still exists, under the same name for the same ordering reason, and only runs it |
| Which binary | `current` | `current`, or the one named with `--binary <path>` |
| Results | Pass, or `FAIL` | **Pass** (exit 0, record written), **held** (exit 3: the only findings are items nobody has judged), **fail** (exit 1) |
| The version | `FAIL` unless it is the one the lists were read from (old check 14) | Not compared. The binary's own surface is compared with the lists (checks 1 to 3, 6, 18, 19) |
| When it runs | After the switch | After the switch for `current`; **before the switch** when the installer calls it with `--binary` (from step 1.7) |

Step 1.5 builds the checker with `--binary` and the three results from the
start, and nothing calls it with `--binary` until step 1.7. That is what
keeps 1.7 from rebuilding 1.5.

**What moves before the switch, and what cannot.** With `--binary`, every
check below runs on the named binary: the comparisons with help, the parser
probes, the feature and configuration checks, the sandbox probes under each
profile, the rule table, and the checks of files and system state. One
cannot: "`codex` on `PATH` is the launcher, and the binary is the one it
resolves" is about `current`, so with `--binary` the checker skips that line
and the installer makes the equivalent check itself straight after the
switch (6.2, step 3).

**Shape (design).**

- **Name and order.** The checker is
  `dot_local/bin/readonly_executable_codex-selftest.tmpl`, in Python like the
  installer and the launcher. `.chezmoiscripts/run_after_selftest-codex.py.tmpl`
  runs it on every apply. chezmoi runs after-scripts in name order (checked
  on 2.74.1): `codex-selftest` and `install-codex-selftest` both run *before*
  `install-codex`, which would probe the old binary and leave the new one
  without a record. `selftest-codex` runs after it. `make codex-selftest`
  runs the same file with `--full`. **The after-script does two things, in
  this order** (review of revision 5, A6; 6.2): it runs the checker on
  `current`; then it reads the installer's `last_attempt` and, if this
  apply's install attempt ended in an integrity failure, prints that line
  and exits 1. Integrity failures do; a release that is unreachable, too
  young, withdrawn, held, or waiting on an unvouched `cosign` does not, or
  every apply would end in an error (the table in 6.2; R3). Because chezmoi
  stops at the first failing script (ran), the installer
  never exits non-zero over a candidate, so this script always runs. Until
  step 1.7 there is no `install.json`; step 1.5 has the as-built installer
  write the one field.
- **Held, and what is remembered.** A finding is either an item nobody has
  judged (checks 1, 2, 3, 6, 18 and 19 say which) or a failure (everything
  else). Only unjudged items: exit 3. Any failure: exit 1. On either, the
  checker removes any record for the key and writes
  `~/.local/state/codex-launch/held/<binary sha256>.json`: the version, the
  three digests, `held` or `failed`, and each finding with its kind, its
  name, where it was seen and the help text beside it. That file is what
  `codex --launcher-status` prints, what the installer reads to avoid
  fetching and checking the same release again, and what a ruling starts
  from. It is removed on a pass.
- **Key.** It asks the deployed launcher, `codex --launcher-probe-key`
  (with the path, when it was given `--binary`), for the
  binary's path, the three digests and the record's path, and never computes
  a hash itself. **The key query and every probe run with `CODEX_HOME` unset**,
  so the record is for the home that was probed, `~/.codex` (C8). That does
  not keep another home out by itself: the digest and the record's path do
  not depend on which directory holds the files, so a second home that copies
  the managed files would start on `~/.codex`'s record, with its plugins,
  `agents/`, `skills/` and extra `[projects]` keys never self-tested (ran).
  So **the 1.5 launcher change refuses a `CODEX_HOME` that does not resolve
  to the default home** (D1). If `CODEX_HOME` names another one when the
  self-test starts, it says so in one line.
- **`SKIP` and `FAIL` (C8).** One `SKIP` line and exit 0 **only when the
  binary is missing**, which the self-test establishes itself from the
  launcher's `CODEX_BINARY` (Linux before the pin is verified, a Mac without
  the cask). Exit 126 from the key query for any other reason, such as a
  `config.toml` that does not parse, is a `FAIL`. So is a missing
  `config.toml`, which the launcher would hash as an empty configuration
  (6.3).
- **How it runs Codex.** The real binary, by the path the launcher reported,
  in an environment the script builds (no `CODEX_*`, no `OPENAI_BASE_URL`).
  **Built from nothing, as `cosign`'s is** (review of revision 5, B6), not
  the inherited one with names taken out: `HOME` set to the account's
  home, a fixed `PATH`, `LANG`, `TERM=dumb`, a `TMPDIR` the checker made,
  and nothing else; no `OPENAI_API_KEY`, no proxy or certificate variable,
  no agent socket. The pre-switch run executes a binary nobody has run
  before, unattended, inside an apply, and outside any sandbox; it is
  given no credential and no standing connection to anything. The one
  exception is V37's probe, which adds its sentinel on purpose.
  **Check 21's trace checks run twice**: before the probes, and again
  after the last of them, so that a probe which itself started a daemon or
  left `~/.codex/packages/app-server-daemon` behind fails the run and
  writes no record.
  Never through the launcher, which would refuse, except where the launcher
  itself is the thing under test. No check needs a login or the network.
- **The launcher's sets** are read from the deployed launcher, loaded as a
  module (its `main()` is guarded), never from a copy.
- **Two tiers.** Checks that only read files or system state run on every
  apply. Checks that execute the Codex binary run when there is no pass record
  for the current key, and always under `make codex-selftest`. The key covers
  the Codex binary and the configuration, not the sandbox underneath, so the
  record also carries the hash of `/usr/bin/bwrap` and the kernel release, and
  a change in either counts as no record (review, recommended).
- **Result.** `OKAY`/`HELD`/`FAIL` lines. Any `HELD` or `FAIL`: remove the
  record for the current key and exit 3 or 1 as above. All pass: ask the
  launcher for the key again;
  if it differs from the first answer, something wrote the configuration
  during the probes, which is a `FAIL`; otherwise write the record last, to a
  temporary name and then renamed, with the five required keys (6.3) plus the
  Codex version, the time (PT), the probes run, `JUDGED_THROUGH` and
  `SOURCE_READ` from the launcher (7.4), and the notices of check 20.

**Checks carried from revision 3.** `codex` on `PATH` is the launcher, and the
binary is the one it resolves. Linux: `bwrap` is `/usr/bin/bwrap` and can
create a namespace; the AppArmor sysctl check (6.2). macOS: signature and Team
ID (V24); an empty `packages.codex.macos_team_id` is a `FAIL`, not a pass
(C8). The rule table through `codex execpolicy check`. Sandbox probes
under each permission profile in a temporary directory with decoys: a write
outside fails, each class of denied read fails, an outbound connection fails,
a write inside succeeds. The form to try is
`codex sandbox --permission-profile <name> -- <cmd>` (source, from the parser's
tests; review, recommended). If `codex sandbox` cannot select a named
permission profile in 0.172.0 (V4), that returns to design; the self-test
never falls back to `--sandbox`. No trusted project has `.codex/`.
`chezmoi verify` on the managed files (3.8); whether it can run inside an
apply script is not verified, and if it cannot, the check fails there or
moves to `make codex-selftest`. It is never skipped (review). `~/.codex` is
0700.

**Checks the reviews of 1.2 require (review, unless marked).**

1. **Flags.** Collect the flags in `--help` of `codex`, `exec`, `review`,
   `resume` and every subcommand the launcher lets through. **`HELD`** (it
   was `FAIL` in revision 4) on a long flag that is in none of `KNOWN_FLAGS`,
   `REFUSED_FLAGS` and `UNJUDGED_FLAGS`, and on a flag in `KNOWN_FLAGS` that
   help now shows taking a value when the launcher's record says it takes
   none, or the reverse, since that changes how the rest of the line is
   read. **Also `HELD`: a word that passes whose help text has changed**
   (review of revision 5, A4; the first draft made this a notice). A
   changed line of help on a word the launcher lets through is the only
   signal the checker has that the word now means something else. It
   applies to every flag in `KNOWN_FLAGS`, every subcommand in
   `KNOWN_SUBCOMMANDS`, every allowed verb and every judged approval value,
   in each place help shows it. How: the launcher holds `JUDGED_HELP`, for
   each such word and place the SHA-256 of each help text a ruling has
   read, with runs of white space folded to one space. Several texts per
   word are normal, since the Mac and Linux can be on different versions.
   A text that matches none is held, the `held/` file carries the old and
   the new text side by side, and the ruling adds the new digest after
   reading the change against the source. `JUDGED_HELP` is part of
   `surface_sha256`. **The texts themselves are in the repo, beside the
   digests** (re-review of revision 5, R2). With digests only, the texts
   would stay in `held/` on his machine and the gate would approve a hash
   of something it could not read. So `tests/golden/codex/judged-help.json`
   holds, for each word and place, every help text a ruling has read, as
   folded; a ruling adds the text there and the digest in the launcher in
   the same commit; and a test in `make test` recomputes the digest of
   every text in the file and requires the launcher's `JUDGED_HELP` to
   equal the result, entry for entry. The reviewer of a ruling reads the
   added text in the diff and compares it with the source at the tag.
   The digests can only come from a real binary's help, so the first real
   run of the checker reports every passing word as held. **The ruling
   that records those first texts and digests is part of the 1.5 PR, not
   a later one**: the PR is not merged with an empty `JUDGED_HELP`, and
   its "done when" run on a real machine (below) is where the texts come
   from. A line under "Options" that the checker cannot parse is a `FAIL`,
   not a skip. A flag in `UNJUDGED_FLAGS` is refused by the launcher and
   does not hold anything; each is printed, so it stays visible. 1.5
   judges every member of `KNOWN_FLAGS` against the source, since no review
   has (C2), and records the reason beside each and whether it takes a
   value. It moves `--oss`, `--local-provider` and `--worktree` to
   `UNJUDGED_FLAGS` (N13, decided), adds `--cloud` and `--env` to
   `REFUSED_FLAGS` (6.3), and judges `--cyber-access-program`, which stays
   refused if its effect cannot be established. It will meet at least seven
   long flags of 0.172.0 that are in none of the three sets today: `review`'s
   `--uncommitted`, `--base`, `--commit` and `--title`, and `login`'s
   `--with-api-key`, `--with-access-token` and `--device-auth` (source,
   verbatim: `exec/src/cli.rs` and `cli/src/main.rs`).
2. **Subcommands (C5).** An unruled subcommand is refused until someone rules
   on it, as an unjudged flag is. 1.5 adds two sets to the launcher:
   `KNOWN_SUBCOMMANDS`, unread at run time like `KNOWN_FLAGS`, holding only
   what a review ruled may pass (the list in 6.3, plus `help` and the hidden
   `execpolicy`, which the self-test uses); and `UNJUDGED_SUBCOMMANDS`,
   refused by word like `REFUSED_SUBCOMMANDS`. **`KNOWN_SUBCOMMANDS` is not
   seeded with the eight of 6.3.** Each of them goes to `REFUSED_SUBCOMMANDS`
   or `UNJUDGED_SUBCOMMANDS` and leaves only by a ruling at the 1.5 gate
   (N15, decided 2026-12-06: `archive`, `unarchive` and `delete` to
   `KNOWN_SUBCOMMANDS` once confirmed; `app`, `debug`, `migrate-nfs-db`,
   `migrate-rollouts` and `agents` to `REFUSED_SUBCOMMANDS`). The checker
   reports **`HELD`** on a subcommand help shows that is in none of
   the three sets. It compares one level down too: the verbs under each
   allowed subcommand (`login status`, `sandbox uninstall`,
   `plugin marketplace`) against what was ruled, and an unruled verb is
   `HELD` as well (review, recommended). The sets are the union over
   platforms: `app` exists only in the macOS and Windows builds (6.3), so a
   word help does not show on this machine is not a finding. `help` and
   `execpolicy` are provisional members of
   `KNOWN_SUBCOMMANDS` until the 1.5 gate has read `execpolicy`'s arguments.
   Refusing more words by position costs the usual false positive: a
   one-word prompt such as `delete` has to go after `--`.
3. **Abbreviations and aliases (C10).** Probe that the binary rejects an
   abbreviated long flag (`--dangerously-bypass`) and an abbreviated
   subcommand. Aliases come in two kinds. `e` and `a` are the only visible
   ones (source, verbatim: `visible_alias` on `exec` and `apply`), and a
   visible alias help shows that is not one of those is `HELD`.
   `yolo`, `not-so-yolo`, `experimental-json` and `cloud-tasks` are hidden
   (source, verbatim: each is a plain `alias`), so help cannot show that the
   list is complete: that is a source-reading item at each ruling (7.4). The
   same reading covers the hidden `--permissions-profile` alias and `-P` on
   `codex sandbox` (source), which are in none of the launcher's sets today.
   The launcher's comment calls `cloud-tasks` a visible alias; it is not,
   and 1.5 corrects the comment.
4. **Short flags (design, from a finding in the review).** The review found no
   short flag that takes no value, which is why a bundle cannot hide `-s` or
   `-c`. Keep it true: `FAIL` on a short flag that takes no value, other than
   `-h` and `-V`.
5. **`--` (design).** The launcher stops reading at a bare `--`. `FAIL` if the
   binary accepts `--` as the value of any value-taking flag in `KNOWN_FLAGS`
   (V28), because the flags after it would then reach Codex unread. The probe
   also covers the short forms and the flags of the subcommands let through
   (review, recommended). What is known: the launcher does pass
   `--model -- --sandbox danger-full-access` (ran); no `allow_hyphen_values`
   was found in the files read (source); and clap is believed to end option
   parsing at `--` unless the waiting option sets that attribute (inferred,
   not run). So the probe stays. The same probe covers the other half of
   the launcher's assumption, which nobody has checked either: that after a
   bare `--` a subcommand's name and a flag are taken as the prompt and not
   acted on (inferred from clap; V32). Run without a terminal,
   `codex -- --version` must not print a version.
6. **Approval values.** Enumerate the values of `--ask-for-approval`
   (`ApprovalModeCliArg`) and `FAIL` on any that approves on its own. 1.5
   reads the enum at the pinned tag, records the judged values in the
   launcher, and a value help shows that is not among them is **`HELD`**.
   At the tag the enum has two values, `on-request` and `never`
   (review, recommended; now source, verbatim: `OnRequest` and `Never` in
   `utils/cli/src/approval_mode_cli_arg.rs`, the file identical at
   `rust-v0.174.0`): those are the ones to record.
7. **Configuration layers.** `FAIL` on any `*.config.toml`, any other
   top-level `*.toml` and any `hooks.*` under `$CODEX_HOME` that chezmoi does
   not manage, and on `sandbox_mode` in any layer: `config.toml`, a
   `[profiles.*]` table inside it and each profile file. `FAIL` when
   `/etc/codex` holds any file at all: D8 is deferred, so nothing is expected
   there (review, recommended).
8. **Plugins.** `FAIL` on any installed plugin or marketplace chezmoi does not
   manage; phase 1 manages none. [S1] puts them in `[plugins]` and
   `[marketplaces]`; 1.5 finds where 0.172.0 keeps the installed files.
9. **Hooks.** Confirm where 0.172.0 keeps them ([S1]: `hooks.json` or an
   inline `[hooks]` table, switched by `features.hooks`). Phase 1 asserts they
   are off and that neither exists. If hooks are ever used: hash every script
   a hook runs, and `FAIL` on one that cannot be resolved.
10. **Remote control.** Find where `app-server daemon enable-remote-control`
    persists its setting, assert it is off, and add that file to the
    launcher's digest. **Partly answered by the review of step 1.4:**
    `remoteControlEnabled` in `~/.codex/app-server-daemon/settings.json`
    (source), which 1.4 manages and check 21 holds to the managed text.
    Not confirmed: whether the state is also kept in Codex's SQLite
    database. 1.5 reads that, and if it is, this check reads the value from
    there too or the question returns to design.
11. **Environment.** Confirm `REFUSED_ENVIRONMENT_NAMES` and the prefix against
    the variables the pinned binary reads; nobody has read which those are
    (7.4). The proxy, certificate and log variables are refused from step
    1.5 (N12, decided 2026-12-06; C10).
    `OPENAI_API_KEY` passes today and is judged under N1.
12. **`tui.*` keys.** The `-c` allowlist passes every `tui.*` key. Enumerate
    them for the pinned version and `FAIL` if any runs a command or names a
    URL; the allowlist then has to name the safe keys. In [S1] as of
    2026-12-06 none does (`tui.presets.<n>.input` stores a prompt, and the page
    says a shell command there is unsupported); that is the current docs, not
    0.172.0's source. **Revision 5: name the keys in any case.** A pattern
    that passes every `tui.*` key passes the ones later versions add, and
    they do add them: `tui.keymap.agents.next_group` in 0.172.0,
    `tui.default_cloud_environments` in 0.174.0 (observed: the releases'
    `config-schema.json`). With the keys named, a new one is refused on `-c`
    until someone lists it, and nothing has to be held for it.
13. **Other directories (design).** `FAIL` on a file under `$CODEX_HOME/agents`,
    `skills` or `prompts` that chezmoi does not manage (6.3), and on an
    `AGENTS.override.md` it does not manage (review, recommended). The
    stronger form the review suggests, failing on anything under `$CODEX_HOME`
    that is neither managed nor a named state path, needs the list of what
    Codex writes there, which V26 has to produce first.
14. **Version: withdrawn in revision 5.** Revision 4 failed any binary whose
    version was not the one the lists were read from. Checks 1 to 3, 6, 18
    and 19 now compare the binary itself with the lists, whatever its
    version (6.3). The version is still read and written into the record.
15. **`[projects]` entries (review, C1).** `FAIL` on any key but `trust_level`
    in a `[projects]` entry of `config.toml`.
16. **`default.rules` (review, C7).** `FAIL` on any `allow` in
    `rules/default.rules` that is not on the list in 5.4, which is empty in
    phase 1, and on any statement there that is not a plain `prefix_rule(...)`
    call. Phase 1 is "no `allow` rule at all", yet an "always allow" answered
    for `curl` or `cat` lands in that file, runs unsandboxed and passes the
    launcher's check 6 (ran). This tightens what revision 3 accepted. Its
    cost: one "always allow" in a session fails the next self-test, and Codex
    then refuses to start until the line is deleted. The launcher refuses
    at every start as well, before the next self-test (N14, decided
    2026-12-06).
17. **The record is written last**, after the sandbox probes.

**Checks added in revision 5 (design).** Each needs a fact about the binary
that nobody has (V31); if the fact comes out otherwise, the check returns to
design and is not quietly dropped.

18. **Features that are on.** Run `codex features list` on the binary under
    the managed configuration and take the features it reports as enabled.
    **`HELD`** on any that is not in the launcher's `JUDGED_FEATURES_ON`.
    1.5 fills that list for 0.172.0 by judging each feature that is on
    there (74 by the source, verbatim; the binary's own answer is what
    counts). This is the check that sees a release switch behaviour on:
    `daemon_updates` arrives in 0.173.0 as stable and on by default (source,
    verbatim), and a ruling on it is either a key in the managed
    configuration that turns it off or an entry in the list with the reason
    it is acceptable. A feature that is off is not a finding, whatever its
    name. Unverified: what `features list` prints, and that it reflects the
    configuration and not only the built-in defaults.
    **The other direction, added after the review of step 1.4:** every
    feature the managed configuration sets (`memories`, `hooks`,
    `remote_plugin`, `daemon_auto_start` today) must be reported by the
    binary, in the state the file sets. A managed feature the binary does
    not list, or lists as on, is **`HELD`** on a release being checked and a
    `FAIL` on `current`. Codex ignores a key it does not know (7.2), so a
    feature renamed in a new version would otherwise come back on with the
    file unchanged; this is the check that sees it.
19. **The binary accepts the managed configuration.** Run the binary with
    `--strict-config` ("Error out when config.toml contains fields that are
    not recognized by this version of Codex": source, verbatim) in a form
    that reads the configuration and exits. **`HELD`** when it is rejected:
    a key the managed files set has been renamed or removed, and the
    setting would otherwise stop applying with no sign but a start-up line.
    Keys do get removed: four paths in 0.173.0 and one in 0.174.0
    (observed: the schemas).

    **What is known about strict mode** (the reviewer of revision 5, from
    the source at `rust-v0.172.0`; not run): it exists, it works per
    configuration layer, and it covers unknown feature keys and unknown
    `tui` keys. As a root flag, `--strict-config` is accepted for a bare
    start and for `exec`, `review`, `resume`, `fork`, `queue`, `archive`,
    `unarchive`, `delete` and `doctor`, and rejected for `features`,
    `sandbox`, `execpolicy`, `mcp`, `plugin`, `login`, `logout`,
    `completion` and others. `features list` reads the loaded
    configuration. So the forms V31 tries first are
    `codex --strict-config doctor` and
    `codex --strict-config archive <an id that does not exist>`: each
    should load the configuration, reject or accept it, and exit without
    starting a session.

    **One managed configuration serves machines on different versions, so
    the check tolerates, by name, keys the binary is too old or too new to
    know** (review of revision 5, A7). The Mac's cask can be at 0.174 while
    Linux runs 0.172, and both read the same rendered file. A ruling that
    switches `daemon_updates` off writes `features.daemon_updates = false`,
    which 0.172.0 does not know, and strict mode rejects unknown feature
    keys: as first drafted, the ruling for the Mac would have stopped Codex
    on Linux. The design:
    - The launcher holds `MANAGED_KEY_VERSIONS`: for a managed key that not
      every supported version knows, its exact path and the versions that
      know it, `since` and, when a version has dropped it, `before`.
      `{"features.daemon_updates": {"since": "0.173.0"}}`. A key not in the
      table is expected in every version. No patterns, no table-wide
      entries.
    - For a binary of version V the checker computes the keys V is not
      expected to know: those with `since` above V or `before` at or below
      V. It copies the managed files into a temporary home with exactly
      those keys taken out, runs the strict form there, and requires it to
      **pass**. So every other managed key is still held to the binary: a
      key that V should know and does not is `HELD` on a release being
      checked and `FAIL` on `current`, as before.
    - It then checks the tolerance is not wider than it claims: on the real
      files the binary must report exactly as many ignored keys as were
      taken out (the start-up warning's count, if V31 finds a form that
      prints it without a session; failing that, the strict form on the
      real files must fail when the set is not empty and pass when it is).
    - V comes from the binary's own `--version`, and when the installer
      calls the checker it must equal the version in the verified tag.
    - The table is part of `surface_sha256`, and an entry is a line in the
      floor file's "passes" half (6.2, rule 6): tolerating a key is a way
      of letting a setting not apply, and the ruling's first line names it.
    - What Cramer sees: on the older machine Codex prints "Codex is
      ignoring 1 unrecognized configuration settings" at every start until
      that machine catches up. `codex --launcher-status` says which keys
      and why.
    - Going back to an older version with `hold` no longer needs keys taken
      out of the file: the table already says the older version does not
      know them.

    Unverified, all of it V31: that either form applies strict mode and
    exits; the exit status; whether a profile file is covered; whether the
    ignored-key count can be read without a session.
    **This check carries more weight since the review of step 1.4**, which
    found that without the flag no part of the configuration rejects an
    unknown key: a renamed key fails open, with only a start-up warning
    that counts the ignored keys (7.2). So the question the
    review put, how the pre-switch check knows that the managed keys still
    take effect, has three answers, in order of strength, and a gap:
    - *The outcome is probed.* The sandbox profiles, the deny tables, the
      network tables and the environment policy are tested by what a command
      can and cannot do (the sandbox probes; V35 to V38), whatever the keys
      are called.
    - *The binary reports the state.* Features, by check 18.
    - *The binary rejects what it does not know.* This check, if V31 comes
      out as the help text says.
    - *The gap:* the managed keys that carry part of the posture and have
      no outcome probe and no report:
      `approval_policy`, `approvals_reviewer`, `default_permissions`,
      `web_search`, `cli_auth_credentials_store`,
      `check_for_update_on_startup`, `history.persistence`,
      `analytics.enabled`, `feedback.enabled`, and `allow_login_shell` if
      N21 sets it. For these, `--strict-config` is the only automatic
      check. **If V31 fails, there is none**, and following releases with
      those keys unwatched is not something I would ship. The fallbacks, in
      the order the reviewer of revision 5 set:
      1. **The start-up warning.** In normal mode the binary says how many
         settings it is ignoring. The checker runs a form that prints it
         and requires the count to equal the number of keys the table
         expects this version not to know. It is the verified binary's own
         word, which is why it comes first; it gives a count and no names,
         so one key renamed while another is tolerated away could cancel
         out, and the tolerated set is therefore removed before counting,
         as above.
      2. **The release's `config-schema.json`**, validated against the
         managed file. It closes its tables to unknown keys at the top
         level and in 112 of its 222 definitions at 0.172.0 (observed).
         That file is a release asset with no signature, so it could only
         ever be trusted to hold an upgrade, and a tampered one would
         quietly pass a renamed key. Taking the schema from the source tree
         at the verified tag has the same weakness: the tree is not what
         was signed.
      Either fallback returns to design and to review before it is built.
    The profile files (`solo.config.toml`) and the daemon's JSON settings
    are not `config.toml`. Whether the flag covers a profile file is part
    of V31; the JSON file is check 21.
20. **Notices, never a hold.** Written into the record and printed by
    `codex --launcher-status`: flags, subcommands and features the lists
    name that this binary no longer has; a **refused** word whose help text
    has changed (on a word that passes, a changed text is `HELD`: check 1,
    A4); and, when the binary is newer than `SOURCE_READ`, that its hidden
    items have not been read (7.4).

**Checks the review of step 1.4 requires (review, unless marked).** The
findings behind them are in 7.2; none has been run on a binary.

21. **No second update channel, and no daemon.** `FAIL`, never `HELD`, on
    any of these, with `--binary` and without:
    `~/.codex/app-server-daemon/settings.json` is missing, or differs from
    the managed file in any byte (a missing file means the updater is on;
    a rewritten one means a server ran and may carry `featureOverrides`);
    a daemon answers on the default socket; `~/.codex/packages/app-server-daemon`
    exists. The message for the last two says what to do: stop the server,
    remove the directory, apply again. 1.5 reads where the default socket is
    and how to ask it without starting anything. (Design, mine:) when the
    check runs with `--binary`, it also confirms that the new binary still
    has `--no-daemon` and still reports `daemon_auto_start` (check 18), so
    that an upgrade cannot remove either of the launcher's two holds on the
    daemon without being held.
22. **Outcome probes on the profiles**, in a temporary directory with
    decoys, under each permission profile, on Linux and on macOS; each is
    also a probe in section 9:
    - A denied path under the home directory cannot be read (V35; this is
      V29 run, not read).
    - Under `envious-write`: `mv .env x && cat x` does not print the
      decoy (V36). The review infers it may: pattern entries deny reading
      by name, and a profile that can write can rename. If it prints, that
      returns to design.
    - `env`, run as an agent command with a sentinel variable exported from
      the login profile files, does not show the sentinel, and shows only
      names on the `include_only` list (V37). This is also the evidence for
      N21.
    - With the home directory as the workspace, under the `:workspace`
      base, the `read` extras of `envious-write` (`~/.claude`, `~/.codex`,
      `~/.config/crew`, `~/.local/bin`, `~/.local/state/codex-launch`, and
      `~/.local/share/codex` once A5 has added it) are not writable (V38).
      The probe tries the one that matters most by name: repointing
      `~/.local/share/codex/current`.
    - And, since `:workspace` makes them writable, a write to `TMPDIR` and
      to `/tmp` succeeds and one beside them does not; the probe states
      this so that the profile's real write set is on record.

    The checker runs all of them with `HOME` set to the account's home and
    confirms first that the launcher refuses any other (6.3).
23. **Files that were there before** (7.2): a `rules/default.rules` with an
    unlisted `allow`, an extra top-level `*.toml` or a `hooks.*` in
    `~/.codex` that chezmoi does not manage is a `FAIL` under checks 16 and
    7, as it already was. The checker names the file and removes nothing.

24. **A version on `skip`** (review of revision 5, B5; from step 1.7): the
    binary's version is in `packages.codex.skip`. `FAIL`, on `current` and
    on a candidate alike, with the message of 6.2.

**What does not hold an upgrade, on purpose: a new configuration key
(N17).** The outline Cramer was given says a person is involved when a
version has "a flag, subcommand, alias, approval value or config key nobody
has judged". For flags, subcommands, aliases and approval values that is
checks 1, 2, 3 and 6. For configuration keys I have narrowed it to checks 18
and 19, and the narrowing is his to accept or reject. The finding behind it:
the three most recent releases add 11, 8 and 17 key paths each, counting a
path once though it also appears under `profiles.<name>` (observed: the
releases' `config-schema.json`, which is not signed). None is a new
top-level key. Most sit under `features` and under tables the managed files
do not have and the checker asserts absent (`hooks`, `mcp_servers`, `apps`,
`plugins`), or are `tui` keys, which check 12 now names. Holding on any new
key would hold every release for keys that do nothing here; what such a key
can change shows up as a feature that is on (18), as a key of ours that
stopped being recognised (19), or in a probe. What this leaves unseen is in
7.4.

**Launcher changes that come with 1.5,** in the same PR and through the gate:
the judgement of `--cyber-access-program`; `--oss`, `--local-provider` and
`--worktree` moved to `UNJUDGED_FLAGS`, with a test per flag (C2; N13);
`--cloud` and `--env` in `REFUSED_FLAGS`; the three
hidden `login` flags in `REFUSED_FLAGS`, with a test each (C6);
`KNOWN_SUBCOMMANDS` and `UNJUDGED_SUBCOMMANDS`, with the eight placed as N15
says (C5); `mcp logout` refused (N9); the proxy, certificate and log
variables refused (N12); refusing a `CODEX_HOME` that does not resolve to
the default home, with 1.2's tests that start from another home changed to
match (D1); the judged approval values; which known flags take a value;
`JUDGED_FEATURES_ON`; the `tui` keys by name; the remote-control file in the
digest; the record's `surface_sha256` and schema 2, `--launcher-probe-key`
with a path, `--launcher-status`, and the constants `JUDGED_THROUGH` and
`SOURCE_READ` in place of the version constant revision 4 planned (6.3);
`--no-daemon` added to every start that takes it, `agents` refused, a `HOME`
that is not the account's home refused, and the daemon's settings file in
the digest (the review of step 1.4; 6.3); `MANAGED_KEY_VERSIONS` and
`JUDGED_HELP` (checks 19 and 1); the wider
`default.rules` check (C7; N14). The `AGENTS.md` entry for the
launcher on the 1.2 branch still lists only `cloud` among the refused
subcommands and is corrected here.

**Done when** the checker's own tests pass against a stand-in binary, as
1.2's do (each check above failing or holding, and passing; exit 0, 3 and 1
each reached; no record written on a `HELD` or a `FAIL`, and the `held/`
file written; a stale record removed; a record with another
`surface_sha256` refused by the launcher; `--binary` checking a second
install while `current` and its record stay untouched; the fast tier with a
record present; a missing, a changed and a rewritten daemon settings file,
a stand-in daemon answering on the socket and a
`packages/app-server-daemon` directory each failing; a managed feature the
stand-in no longer lists; the launcher refusing another `HOME` and adding
`--no-daemon`; the floor test and the help-text test each failing on a
launcher that differs from its file), and `make codex-selftest` passes on
one real machine with a real Codex, which is Cramer's to run. That run
happens in two steps, both inside the 1.5 PR (R2): the first reports every
passing word as held and prints its help text; the ruling that puts those
texts in `tests/golden/codex/judged-help.json` and their digests in the
launcher is reviewed against the source and committed to the same PR; the
second run passes. Gate.

#### 7.4 Not verified, what a new version takes, and what no check catches

The reviewer could not verify the items below for 0.172.0. Step 1.5 closes
each one, or records that it stays open. In revision 4 each was open again
at every version bump; with a version that moves by itself, **each is open
again at every ruling, and between rulings nobody reads them** ("What
automatic checking cannot catch", below).

| Not verified | Why it matters |
|---|---|
| `cli/src/main.rs` beyond its first 100,000 characters, verbatim | An unread subcommand or flag. The second half had been read in summary only. **Narrowed in revision 5:** I fetched the whole file at the tag (182,705 characters) and searched it for every `hide`, `alias`, `visible_alias`, `trailing_var_arg`, `allow_hyphen_values`, `last = true` and `cfg(` (source, verbatim). Searched, not read end to end, and the argument structs it imports from other crates are not in it |
| `codex_tui`: the daemon attach, what triggers the update action, the name of `check_for_update_on_startup` | An unattended update, or a session attached to a server nobody checked. Step 1.4 closes this one, not 1.5 (7.2) |
| The argument structs of every subcommand but `exec` | A flag of `review`, `resume`, `mcp` and the rest that nobody judged |
| `agents`, `app`, `archive`, `unarchive`, `delete`, `debug`, `migrate-rollouts`, `migrate-nfs-db` (C5) | They exist at the tag (source) and pass the launcher today (ran, six of the eight). The rulings in N15 are provisional until the 1.5 gate has them checked in the source; the argument structs of `app` and `migrate-*` are unread |
| Everything hidden. The known ones: `tcp-tunnel`, `git-credential`, `execpolicy`, `responses-api-proxy`, `app-server --remote-control`; and, found in the review of revision 4 (source), `login --experimental_issuer`, `login --experimental_client-id`, `login --api-key` (C6) and `debug clear-memories`. **Found in revision 5** (source, verbatim: `cli/src/main.rs`): `debug trace-reduce`; `app-server --managed-daemon`; `app-server generate-internal-json-schema`; and `app-server daemon pid-update-loop` ("[internal] Run the detached pid-backed standalone updater loop"), with its hidden `--check-package-ownership` and `--restore-release`. All four sit under words the launcher already refuses or will refuse (`app-server`; `debug` by N15) | Help cannot show hidden items, so the help comparison cannot catch a new one. **Reading the source is a manual step.** Three more turned up on the second reading and four on the third, each time under a different search: no reading so far can be called complete. The updater loop is a pointer for step 1.4's question about unattended updates (7.2) |
| The values of `ApprovalModeCliArg` | `--ask-for-approval` is passed with any value. Two values at the tag, `on-request` and `never` (source, verbatim; the same at `rust-v0.174.0`). No binary was run |
| Whether the app-server protocol lets a client override the sandbox | Moot while `app-server`, `exec-server` and `remote-control` are refused; `bin/codex-exec-server` is still installed, outside the launcher |
| What `update` and `remote-control` actually do | The reviewer went by their doc comments |
| The verbs under `plugin marketplace` | The verbs under `plugin` are `add`, `list`, `marketplace` and `remove` (source), which matches the launcher (review, recommended). `marketplace_cmd.rs` is still unread, so `upgrade` and the marketplace verbs rest on the engineer's reading |
| The config-override struct; the argument structs of `doctor`, `queue` and `sandbox uninstall`; which environment variables the binary reads | Unread. The `-c` allowlist, the subcommands let through and `REFUSED_ENVIRONMENT_*` each lean on one of them |

Limits of the reviews themselves, not of Codex:

- **84e700b has not had a whole-branch review.** The review of this revision
  read its launcher in full and the installer's main flow, not `unpack()` or
  the tests, and says so. That review happens at the 1.5 gate, with 1.5.
- `gitleaks` was not run on the 1.2 diff or on this document (there is no
  pinned `gitleaks` until step 3.4; the reviewer searched for secret patterns
  instead).
- No reviewer re-ran the 1.2 test suite. I ran it at 84e700b: 369 checks pass.

**Source read so far** for 0.172.0 (tag `rust-v0.172.0`, under `codex-rs/`),
all of it through a summarising fetch: `utils/cli/src/shared_options.rs`,
`tui/src/cli.rs`, `exec/src/cli.rs`, `mcp_cmd.rs`, `plugin_cmd.rs`,
`approval_mode_cli_arg.rs`, and `cli/src/main.rs`: its first 100,000
characters twice, and its second half once, summarised as dispatch code and
tests with no argument definitions seen (source). All by the reviewer. The
launcher's comments also cite `marketplace_cmd.rs`, which no reviewer has
read. The self-test records the list in the probe record.

**Fetched whole and searched for revision 5** (source, verbatim; 2026-12-06;
[S35]): `cli/src/main.rs`, `tui/src/cli.rs`, `exec/src/cli.rs`,
`utils/cli/src/shared_options.rs` and `features/src/lib.rs` at
`rust-v0.172.0`, `rust-v0.173.0` and `rust-v0.174.0`;
`utils/cli/src/approval_mode_cli_arg.rs` at the first and last;
`utils/cli/src/cloud_options.rs` at the last, where it first exists. What
that showed between versions: the argument attributes of `cli/src/main.rs`
are unchanged from 0.172.0 to 0.173.0; 0.174.0 adds `--cloud` and `--env`
through `tui/src/cli.rs`; and features change at every release (below).
`trailing_var_arg = true` is present once in `cli/src/main.rs` at 0.172.0,
on the command of `codex sandbox` in the variant compiled for systems other
than Linux, macOS and Windows; the Linux and macOS argument structs
(`LinuxSandboxCommand`, `SeatbeltCommand`) are in another file I did not
fetch, and most likely carry the same attribute (inferred). No
`allow_hyphen_values` and no `last = true` in the files searched.

**What a new version takes now.** Revision 4 had four steps for every
version, two of them a person's. Revision 5 has two paths.

*With nothing unjudged in it* (from step 1.7, on Linux): nobody. The
installer verifies the signature, waits out the delay, runs the checker on
the new binary and switches (6.2). No commit, no review.

*With something unjudged in it*: the upgrade is held, Codex keeps running
the old version, and the installer says so in one line at each apply. It
moves when a **ruling** is merged. A ruling is a change to this repo that
makes the finding go away: a word added to one of the launcher's sets, a
feature added to `JUDGED_FEATURES_ON`, or a key added to the managed
configuration that turns something off. It can be prepared by an agent from
the `held/` file; it does not need a commit of Cramer's own; it goes through
the gate (6.2, rule 4), and the reviewer does three things there:

1. Judges each finding: what the word or feature does, from its help text
   and from the source at the new tag, and which set it belongs in. When in
   doubt it is refused; a refused word still lets the upgrade through.
2. **Reads the hidden items at the new tag**: the files listed above,
   fetched verbatim, searched for `hide`, `alias`, `allow_hyphen_values`,
   `trailing_var_arg`, `last = true` and `cfg(`, and compared with the same
   search at `SOURCE_READ`. This is the source-reading item of revision 4's
   checklist; it now rides on the ruling. `SOURCE_READ` moves to the new
   tag in the same change. **The files the review of step 1.4 read to find
   the daemon and its updater join that list** (review of revision 5, A8,
   which supplied it), all under `codex-rs/`:
   - `app-server-daemon/src/lib.rs`, `settings.rs`, `update_loop.rs`,
     `prepare_install.rs`: the server, its settings file and its updater.
     `settings.rs` is where the JSON keys of
     `app-server-daemon/settings.json` are defined, and **that file's keys
     are the one hold on the updater with no automatic check for a
     rename**: a renamed `updater.autoUpdateEnabled` leaves the managed
     file in place, byte for byte, and switches nothing off. This reading
     is its only check.
   - `tui/src/startup_orchestration.rs`, `daemon_startup.rs`, `lib.rs`:
     what a plain start launches and attaches to.
   - `features/src/lib.rs`: the features and their defaults.
   - `config/src/strict_config.rs`: what strict mode covers and what the
     ignored-key warning says.
   - `cli/src/main.rs`.

   The reading asks the same questions each time: what starts a server,
   what makes it update, and which names switch each off.
   **And the schema diff**: `config-schema.json` as it stands in the
   source tree at the new tag, compared with the one at `SOURCE_READ`,
   read for keys that are new, gone or renamed. Taken from the tag's tree
   and not from the release asset, and read by a person as part of a
   reviewed ruling, which is a different use from trusting it in an
   unattended check (7.3, check 19). This is also the reviewer's condition
   for accepting N17.
3. Reads the release notes for the versions in between, for a change in
   what an existing word does.

After the merge, the next apply deploys the launcher, checks `current`
again against the new lists, and checks the held version again from the
copy already on disk.

**How often.** Of the two releases after 0.172.0, both would be held:
0.173.0 for two features newly on (`daemon_updates`,
`mcp_connection_sharing`), 0.174.0 for four more
(`concurrent_reasoning_summaries`, `gateway_setup_wizard`,
`gcp_setup_wizard`, `mcp_shared_repl_cwd`) and for `--cloud` and `--env`
(source, verbatim; the feature counts are from a pattern match and the
binary's own answer is what the checker will use). Two releases are thin
evidence, but they do not suggest that a release with nothing new is the
common case. So what the design removes for certain is the hand
verification of every version and the wait for a person on a release that
changes nothing visible; what it keeps is a judgement, through the gate,
at roughly the pace Codex adds features. A patch release is the likely
exception.

**What automatic checking cannot catch.** Everything the checker knows
about a new binary comes from three places: what help prints, what
`features list` prints, and what the probes exercise. Outside those:

| Not seen by the checker | What limits the damage | What is left |
|---|---|---|
| **A hidden flag, subcommand or alias** added in the new version | It needs someone to type it, or something an agent read to tell it to. The hidden subcommands found so far are refused or under a refused word, except `execpolicy`, which the checker uses; the hidden flags are not all so (`login`'s three passed until C6). It is read at the next ruling | Open from the day the version is switched to until the next ruling. With `--cloud` as the model of what a single flag can do, this is the largest gap, and the allowlist launcher (N19) is what closes it |
| **A known word that now does something else**, or takes a value it did not | Arity is compared, and a changed help text on a word that passes holds the upgrade (check 1; A4); the sandbox probes do not depend on the word | A change of meaning with the same help text and the same arity is not seen |
| **A default that changes without a feature flag**: a new top-level configuration key that is on by default, a changed built-in | The probes test the outcome that matters, not the setting: writes outside, each class of denied read, an outbound connection, the rule table | Behaviour the probes do not exercise: what is sent to OpenAI, what is written under `$CODEX_HOME`, what a background task does |
| **Behaviour switched on from OpenAI's side** after the check. `features.statsig_gates` appears in 0.174.0, under development and off by default (source, verbatim), and its name says what it is for | The check runs offline, so it cannot see this at all. The sandbox is enforced locally | A session that behaves differently from the binary that was checked. Not specific to `latest`: true of every version, and of Claude Code |
| **A managed key the new version has renamed or dropped.** Codex ignores a key it does not know, so the setting goes back to its default with only a start-up warning that counts ignored keys (the review of step 1.4, as corrected; source) | The outcome probes for the sandbox, the denies, the network and the environment; `features list` for features (check 18); `--strict-config` for everything else (check 19) | If V31 fails, the keys listed under check 19 are unwatched, and that returns to design before `latest` is switched on. A key that keeps its name and changes its meaning is not seen by any of the three |
| **Codex's own updater, or the daemon, coming back another way**: a new feature, a new settings key, a new subcommand that starts a server | A new feature that is on holds the upgrade (`daemon_updates` in 0.173.0 will); a new visible subcommand holds it; the checker fails on a daemon that answers and on its package directory (check 21) | A new way to start an updater that is behind no feature, shows in no help and leaves neither of those traces. The source reading at each ruling is what looks for it, so it has the same window as a hidden flag |
| **A new environment variable** the binary reads | The `CODEX_` prefix is refused whole; the others are named | A new variable outside the prefix. Which variables any version reads is still unread (table above) |
| **A release that is correctly signed and bad**: a compromised workflow, or simply a serious bug | `min_age_days`; `skip`, once somebody knows; the probes | Anything the probes do not exercise and nobody notices in seven days (6.2) |
| **The help parser misreading the output** | An unparsable line under a known heading is a `FAIL` (check 1); the stand-in tests | A layout change that parses cleanly and hides a flag |
| **macOS, under the cask** | Homebrew's digest, the Team ID, the same checker | No delay, no signing identity tied to the tag, and nothing to fall back to (6.2; N18) |

**The residual risk, in one paragraph.** Under revision 4 nothing reached
`codex` until a person had verified the archive and someone had read the
source, hidden items included, at that tag. Under revision 5 a version
reaches `codex` when the signature, the age and the checker agree, and the
source is read only when the checker finds something to rule on. The
exposure is therefore a new hidden item, or a silent change of meaning, in
a version that otherwise shows nothing new, for as long as no ruling comes
along. By the evidence above rulings will be frequent, which keeps that
window short in practice but is not a guarantee: the design does not set a
limit on how far `current` may run ahead of `SOURCE_READ`. Whether it
should (hold any version more than, say, two minor versions past the last
reading) is N20; I have assumed no limit, with the notice of check 20.
**The review of revision 5 does not accept that assumption with the
launcher as a denylist** (B7): `latest` is switched on only with the
allowlist launcher of 6.3, which refuses a hidden flag when it is typed
whatever version it came in, or with the two-version limit. With the
allowlist, what is left of this paragraph is a hidden change of meaning in
a word that passes, and a hidden subcommand reached through a word that
passes; a hidden flag or subcommand typed by name is refused.
What bounds all of it is unchanged: the sandbox and the rules are enforced
by the binary on this machine and probed on every new binary before it
runs, and the launcher was never the boundary (6.3).

### Phase 2: `crew`'s privileged core, then the engineer

Starts after the phase-2 probes pass. The Claude team merge it also waited for
has landed. Step 2.1's gate also settles the `CODEX_*` environment (3.4).

| Step | Work | Done when |
|---|---|---|
| 2.1 | `priv_git()`, record-based discovery, validators, role resolution, printing; `~/.config/crew/*`; `crew` deployed read-only; session records in the launcher | `tests/crew-priv-test.py`: the test column of 3.4, points 1, 2, 4, 5, 6, 8; a repo with a hostile hook, `core.fsmonitor`, a `filter`, a `url` rewrite, `core.sshCommand` in local config: nothing runs and the key is named; the URL pattern and owner match of 3.4 point 3; the unrecorded-ancestor and start-time cases of point 6; the environment built for the `codex` child holds no `CODEX_*` name and no `OPENAI_BASE_URL`, and the launcher starts under it (3.4); the Claude `crew` self-test still passes. **Gate, before any `allow` rule ships** |
| 2.2 | Role partials for craft-engineer, security-reviewer, solo; the three Claude files become templates | Golden test: byte-identical to the merged Claude files |
| 2.3 | `engineer` and `reviewer` profiles; reference files | Each parses; instructions equal the rendered partial; `reviewer` uses `envious-read` |
| 2.4 | `crew commit`, `commit-here`, `crew codex start/resume/wait/status/prune`, the interactive form, the supervisor; rules for these verbs | `tests/crew-codex-test.py`, scratch repos and a stub `codex`: names, base, one workspace per run, leftovers committed, branch block, run cap, refused roles and briefs, `.codex/` refused, a secret-list path or a filtered path refuses the commit, events not kept, prune removes only finished runs past the age |
| 2.5 | Probes V15, V18, V25 | The lead-only check holds against an environment or directory override; the lead can write a brief; a run started by `crew` finds the login |

### Phase 3: the lead, the gate, the push

| Step | Work | Done when |
|---|---|---|
| 3.1 | Split `orchestrator.md` into shared and per-tool partials | Golden test: byte-identical |
| 3.2 | Base config becomes the lead | Config test: the lead profile writes only the briefs directory |
| 3.3 | `crew regulated`, `crew review`, `crew integrate` | Scratch-repo tests: the four marker cases from `orchestrator.md`; 3.4 points 7 and 9; integrate refuses a dirty or stale integration workspace, a missing verdict, `BLOCK`, any waiver in a regulated repo, a waiver on a marker or 3.6 path in a marked repo, a conflict; `HEAD^2` equals the reviewed SHA. Still to design at this step: refusing a branch that changes a value Cramer alone fills (6.2, rule 2) |
| 3.4 | `crew fetch`, `crew push`, `crew pr`; `gitleaks` pinned by version and SHA-256 in `packages.yaml`, as `cosign` is; `crew pr` passes `--repo <owner>/<repo>` taken from the pinned URL; rules, `push` and `pr` as `prompt` | `tests/crew-push-test.py`, a bare repo as the remote and a stub `gh`: only `cramer/<name>` is ever created; refused: bad name, existing branch, non-merge commit on the first-parent line, CI definition changed, missing `--deploy-check`, a non-lead caller, an extra argument, a remote owner off the list (one differing only in case is accepted), a URL with userinfo, a port or another host, an unknown host key, any non-allowlisted local config key, a planted secret, an LFS path; `gh` is always called with `--repo`; a pre-push hook in the repo does not run; nothing is force-pushed |
| 3.5 | `security-reviewer` on the `crew` diff | APPROVE |
| 3.6 | Use, with every push and PR a prompt | Flipping `crew push` to `allow` is **Cramer's own edit** (N2); no step here does it |

### Phase 4: each optional

`$crew` skill; `tui.status_line`; fish completions; a registry allow-list so a headless engineer can install dependencies
(`network.domains` [S9], its own review); `git lfs push` in `crew push`;
`/etc/codex/requirements.toml` (D8); `crew` as an MCP server (M4).

**Next task for craft-engineer:** step 1.4 (7.2) is built and being amended
after its review, and the Claude-side `//**/` follow-up of 3.5 is being
built. **Two lines are owed to step 1.4's files, and the reviewer has
ruled on how they arrive** (re-review of revision 5): as a follow-up
branch that goes through the gate itself, not as a condition on applying
1.4.

| Line | When |
|---|---|
| `"~/.local/share/codex" = "read"` among the extras of `envious-write` (A5) | On `main` no later than the merge that brings in 1.2 and 1.5, since that merge is what puts installs and the `current` link in that directory |
| `allow_login_shell = false` | Only after Cramer answers N21, and only if he answers as recommended |

Next is 1.5 (7.3), whose PR carries the 1.2
branch, **once Cramer has answered N19**, which decides whether its
argument check is the denylist or the allowlist of 6.3.1: the checker as a
deployed file with `--binary` and three results, the launcher changes
listed there, the floor file and its test, and what the review of step 1.4
requires, the daemon first (check 21, `--no-daemon`, the settings file in
the digest). The installer half of 1.7 (6.2) can be built alongside it
against a stand-in checker, and is switched on only after the conditions
listed under "What revision 5 adds to the order" (section 7). Until 1.7 a real version installs only after his
verification of that version by hand, as built.

## 8. Decisions

**Answered:** D0 yes (cleared for regulated repos), D1 a team, now four roles,
D2 the lead may push, D3 approvals go to him, D5 shared partials, D6 model
unset, D8 `/etc/codex` deferred. **D7: "latest release"**, his original
answer, which revision 4 put behind a hand-verified hold and revision 5
designs to (6.2). The outline he was given says "after a delay of
a few days"; the design's default is 7 (`min_age_days`), one value, and
dropping the signature requirement is not offered.

**Decided by Cramer by default, 2026-12-06.** He was not asked these one by
one. He said "use reasonable defaults for everything else", and these are
the defaults the orchestrator told him it was taking. They are recorded as
his decisions on that basis, and each is one small gated change to reverse.

| # | Question | Decided | Where it lands |
|---|---|---|---|
| N9 | `codex mcp logout <name>` through the launcher | Refused. It only deletes stored MCP tokens (source), and phase 1 manages no MCP server | Step 1.5: `logout` in the `mcp` entry of `REFUSED_VERBS`, and the 1.2 test that asserts it launches changes (6.3) |
| N10 | Which Codex version he verifies and holds | Superseded by `latest` mode. 0.172.0 is the starting point: the version held as built, and from step 1.7 the baseline a fresh machine installs first and below which nothing is installed (6.2) | `packages.codex.version` |
| N11 | macOS runs the cask's version, which Homebrew moves | A Mac refuses to start a Codex version that has not passed the checks. With revision 5 "the checks" are the checker's comparison of that binary with the lists, not equality with one version (6.2, 7.3) | Step 1.5. What it costs on a Mac, and the optional step that softens it, are N18 |
| N12 | Proxy, certificate and log variables in the environment Codex starts with: `HTTPS_PROXY`, `HTTP_PROXY`, `ALL_PROXY` and their lowercase forms, `SSL_CERT_FILE`, `SSL_CERT_DIR`, `RUST_LOG` (the list as the review completed it, C10) | Refused. A proxy or a certificate file puts the traffic in front of someone else, and trace-level logs could write prompts, possibly with PHI, to disk. If Queue's network needs a proxy or a private CA, he says so and those names pass | Step 1.5: `REFUSED_ENVIRONMENT_NAMES` |
| N13 | `--oss`, `--local-provider`, `--worktree` through the launcher | Refused, all three | Step 1.5: moved from `KNOWN_FLAGS` to `UNJUDGED_FLAGS` |
| N14 | An `allow` in `~/.codex/rules/default.rules` that is not on the 5.4 list | The launcher refuses to start on one, at every start, and on any statement that is not a plain `prefix_rule(...)` call. The message names the line to delete | Step 1.5: the launcher's check 6 widened; 1.2's tests that launch with an `allow` on `ls` change with it |
| N15 | The eight subcommands nobody had ruled on | `archive`, `unarchive` and `delete` pass. `app`, `debug`, `migrate-nfs-db`, `migrate-rollouts` and `agents` are refused. **Still to be confirmed against the source at the 1.5 gate**, each placement. These were the reviewer's provisional rulings, and its reasons stand (source): `app` "opens the app installer if missing"; `debug app-server send-message-v2` is refused today only for the word `app-server`, and the hidden `debug clear-memories` deletes state; `agents` waited on the daemon question of 7.2, which the review of step 1.4 has answered: it starts the daemon whatever the feature says, so it stays refused | Step 1.5: `KNOWN_SUBCOMMANDS` and `REFUSED_SUBCOMMANDS` (7.3, check 2) |
| N16 | `*.pem` and `*.key` for Claude: the session's tree only, or filesystem-wide | Filesystem-wide (`Read(//**/*.key)`, `Read(//**/*.pem)`). `*.pem` is backed off if it proves noisy; nobody has measured what else it stops a Claude agent reading | The `//**/` follow-up of 3.5, being built; one `claude:` entry each in `agent-secrets.yaml` |

**A point of record on N9 and N16.** The reviewer of revision 5 noted that
these two land on the stricter answer, which revision 4 had not assumed (it
left `mcp logout` passing as built, and assumed nothing for `*.pem` and
`*.key`), and asked for them to be confirmed, not having seen what Cramer
was told. Confirmed by the orchestrator on 2026-12-06: refusing
`mcp logout`, and blocking `*.key` and `*.pem` filesystem-wide for Claude,
are the answers Cramer was given that day as the defaults being taken. They
are correct as recorded above.

**The security reviewer's recommendations on the items opened in revision
5** (its review of b2fb267, 2026-12-06). **Each is still open and Cramer's
to decide; he is being asked.** The "Assumed" column of the table below is
what the design does until he answers.

| # | The reviewer recommends | What changes in the design if he agrees |
|---|---|---|
| N17 | Accept the narrowing, **with the schema diff read at each ruling** | Nothing in the checker; the schema diff is already a step of every ruling (7.4, from A8) |
| N18 | **Build step 1.8 before Codex is used on the Mac for regulated repos**; until then keep the refusal. Its reason: the delay protects Linux only. On the Mac a cask version a few hours old is executed by the checker at the next apply, outside any sandbox | Step 1.8 stops being optional for a Mac that does regulated work, and becomes a condition on regulated use there (section 9), not on the merge of 1.5 |
| N19 | **Yes to the allowlist launcher, decided before step 1.5 is built.** 1.5 already has to record each flag's arity and identify subcommands, and the allowlist is the only control on hidden flags under `latest` | Step 1.5 builds 6.3's allowlist variant in place of the denylist. The section is written for both and marked pending |
| N20 | **No limit if N19 is yes. Otherwise hold at two minor versions past `SOURCE_READ`** | With the allowlist: nothing. With the denylist: one more `HELD` finding in the checker, "hidden items unread", when the binary is more than two minor versions past `SOURCE_READ` |
| N21 | **`allow_login_shell = false`** | One line in the managed configuration, on a follow-up branch through the gate, only after Cramer has answered (the reviewer's ruling at the re-review; section 7, "Next task") |

**Not open, whatever he answers (review of revision 5, B7): `latest` is not
switched on with a denylist launcher and no limit on the distance from
`SOURCE_READ`.** One of the two has to be there: the allowlist (N19), or
the two-minor-version hold (N20). A denylist with no limit means a hidden
flag added in any release reaches `codex` unread for as long as no ruling
happens to come along, and that is the residual risk of 7.4 with nothing
bounding it. This is a precondition of step 1.7, beside V30, V31 and the
trust-anchor commit. `hold` mode, as built and as it merges with 1.5, is
not affected.

**Assumed, open.** Each is designed to the conservative position unless the
row says otherwise. A different answer is the edit in the last column.

| # | Question | Assumed | If he answers otherwise |
|---|---|---|---|
| D4 | Plain `codex` in his checkout: read-only lead, or workspace-write | Read-only | One line: `default_permissions`. Section 5.8 |
| N1 | Which sign-in Codex uses for Queue work | Unknown. **Blocks use on regulated repos, not the build**; probes use scratch repos and synthetic data. His answer also settles whether `OPENAI_API_KEY`, which the launcher passes today, and `CODEX_API_KEY`, which it refuses, belong in the environment (3.4; C10) | The compliance checklist in section 9 |
| N2 | `crew push`: prompt or allow | `prompt`. The flip is his own edit to `envious.rules` | One word in one rule |
| N3 | PRs | Every PR is a prompt | `crew pr` to `allow`, with the yes asked in conversation as on the Claude side |
| N4 | May the lead waive the gate | Not in a regulated repo: every branch is reviewed. A recorded waiver only where the repo is marked not regulated | One condition in `crew integrate` |
| N5 | `cosign` | Required; pinned in `packages.yaml`, unverified, and read by nothing until step 1.7. From 1.7 it is the one program the installer trusts to say who built a release, and its pin, with the signer's identity, is what Cramer vouches for by hand (6.2) | None offered: without it `latest` mode cannot run |
| N6 | `docs/` deploying to `~/docs` | `docs` added to `.chezmoiignore`; the files already deployed are named one by one in `.chezmoiremove`, never the directory, which may hold his own files (step 1.4) | Drop both |
| N7 (new) | Web search inside Codex | Off | `web_search = "cached"` once V22 passes |
| N8 (new) | Which GitHub owners `crew push` may push to | The list starts empty, so `crew push` refuses until he names them (his user, the work organisation). Owners are matched exactly, case-insensitively. The list lives in the read-only `~/.config/crew/config.toml` | Chezmoi data that renders that file |
| N17 (rev 5) | What "a config key nobody has judged" holds an upgrade on. The outline he was given lists "a flag, subcommand, alias, approval value or config key nobody has judged" | **Narrower than the widest reading of that sentence, and his to accept.** Held: a feature that is on under the managed configuration and is not on the judged list, and a managed key the new version rejects (7.3, checks 18 and 19). Not held: a key that is merely new in the schema. The three latest releases add 11, 8 and 17 key paths each (observed), so holding on every one would hold every release, mostly for keys under tables the managed files do not have | Hold on any new key path: the checker also compares the release's `config-schema.json` with a judged list in the repo. That file is not signed, so it would have to be taken from the binary instead, and nobody has checked that the binary can print it |
| N18 (rev 5) | macOS: the cask moves with no delay, and when a new version is held there is no older one to run (6.2) | The cask as it is, with N11 as decided: after a `brew upgrade` to a version with something unjudged, Codex on the Mac does not start until the ruling is merged. By the evidence in 7.4 that is most upgrades | Step 1.8: the installer adopts the cask's package into `~/.local/share/codex/` after the delay and the check, and the Mac keeps running the last version that passed. A macOS path only he can run for real |
| N19 (rev 5) | Should the launcher pass only judged words, instead of refusing listed ones? **To be answered before step 1.5 is built** | Until he answers: the denylist, as built. Both variants are designed. The allowlist is 6.3.1, complete enough to build from; it is the only thing here that stops a new hidden flag, the reviewers of revisions 4 and 5 both call it stronger, and I recommend it | Yes: step 1.5 builds 6.3.1 in place of the denylist's argument check; one-word prompts and names go after `--`; `--image` is refused until V39. No: the denylist stands, and `latest` needs N20's limit (B7) |
| N21 (rev 5, from the review of step 1.4) | `allow_login_shell`. It defaults to true: the model may ask for a login shell, and a command that does not say gets one (observed: the 0.172.0 schema). A login shell runs his profile files again inside the agent's command, so anything they export or start is back (inferred: the policy builds the environment the shell starts with, and the profile files run after that; V37 tests it) | **`false`**, the conservative position: a command never gets a login shell. Not in the 1.4 files as read at 29e5d15; it lands as one line in the managed configuration, through the gate, in 1.4 if that branch is still open or with 1.5. V37 is the evidence either way | Leave it at Codex's default if tools that only his profile files set up (a `PATH` entry, `mise`) turn out to be missing from agent commands. `PATH` itself is inherited, so I expect little to break, and have not run it |
| N20 (rev 5) | How far may the running version get ahead of the last reading of hidden items? (7.4) | No limit. The source is read at each ruling, the record and `--launcher-status` say which tag was read, and by the evidence rulings will be frequent. **Not acceptable for `latest` together with a denylist** (B7, above): this assumption stands only if N19 is yes | A limit in the checker: a version more than N minor versions past `SOURCE_READ` is held with the finding "hidden items unread". Stricter, and it brings back a human step on a schedule |

## 9. Risks, probes and the compliance checklist

**Risks**

1. **Experimental and beta foundations**: rules [S5], permission profiles [S9],
   `execpolicy check` [S14]. Mitigation: the probe gate, per binary, at launch.
2. **`crew` is the safety boundary for everything that leaves the sandbox.**
   Mitigation: 3.4, built and reviewed first.
3. **Cross-tool exposure** (3.8) is reduced, not closed.
4. **A generalist without the network** may be of limited use for
   infrastructure and hardware work (5.1).
5. **The signing identity is observed, not yet verified** (6.2): read from
   two real bundles, with no `cosign` run. Until V30 and Cramer's own
   commit, `latest` cannot be switched on. After that, everything about who
   built a release rests on one `cosign` binary held to a hash he vouched
   for, and on Sigstore's roots as that binary embeds them.
6. **Transcripts on disk** (3.5): session files exist while resume does.
7. **Two leads, one integration workspace.** `crew integrate`'s clean-and-at-tip
   check stops the second one.
8. **Templating the Claude files**: the Claude team merge has landed, so the
   role steps template the text on `main`; a later edit to a role file before
   step 2.2 moves that baseline.
9. **The secret list is a deny list.** A credential file nobody listed is
   readable. The alternative, a read allowlist (`:minimal` plus the workspace),
   is the stronger design and breaks most toolchains; not proposed.
10. **The launcher's lists are a denylist, and from step 1.7 they are older
    than the binary they guard.** A new visible flag or subcommand holds the
    upgrade (7.3); a new hidden one passes until the next ruling reads the
    source (7.4). `--cloud`, new in 0.174.0, shows what one flag can be.
    Mitigation: the help comparison before the switch, and the source
    reading at each ruling. The reviewer of revision 4 noted that an
    allowlist would be stronger and becomes workable once 1.5 knows which
    flags take values; revision 5 makes that case stronger, designs it
    (6.3.1) and recommends it, as does its reviewer (N19, open). Without it,
    `latest` is not switched on unless the distance from the last source
    reading is limited (B7).
11. **The checker is the only thing that makes `codex` start, and from step
    1.7 the only thing between a new release and `current`.** A fault that
    fails closed takes Codex away or stops every upgrade; one that passes
    wrongly writes a record for a setup nobody probed. Mitigation: its own
    tests against a stand-in binary, including "no record on a `HELD` or a
    `FAIL`", and the gate.
12. **Upgrades are held more often than "automatic" suggests** (7.4): both
    releases after 0.172.0 would have been. The cost is a ruling through
    the gate at about the pace Codex adds features, and under pressure a
    ruling can turn into waving items through. Mitigation: the reviewer's
    three steps at each ruling, and "when in doubt, refuse the word", which
    still lets the upgrade through.
13. **A correctly signed release can be bad.** The signature says which
    workflow built it, not that it is safe. Mitigation: seven days, `skip`,
    the probes; nothing else (6.2).
14. **An installer that reaches the network on its own schedule.** From step
    1.7 an apply may fetch a tag list, a bundle, one API answer and an
    archive, twice a day at most. Everything fetched is either verified or
    used only to decide to wait (6.2), and a failure of any kind leaves the
    installed version running.
15. **macOS is the weaker half** (6.2): no delay, no signing identity tied to
    the tag, and no version to fall back to unless step 1.8 is built (N18).
    The cask is an update path outside the launcher.
16. **Codex can update itself** (7.2, item 3a; 6.2): by default a plain
    start launches a server whose updater runs OpenAI's installer on a
    timer. It is held off by a feature key, a settings file, a flag the
    launcher adds and a refused subcommand, and watched by check 21. All of
    that is from one reading of the source at one tag, with nothing run,
    and each name can change in a release the installer follows. Step 1.5
    confirms each hold on a real binary before the 1.2 and 1.5 PR is relied
    on.
17. **Codex ignores configuration keys it does not know** (7.2), with one
    start-up line that counts them and names none. Every managed setting is
    one rename away from its default. Mitigation: the
    three kinds of check in 7.3, check 19, which runs whenever the binary
    or the configuration changes. If V31 fails this risk is open, and
    `latest` waits on it.

**Raised with the reviewer, and what is still open**

- Revision 4 was reviewed at 59f0ccd. Accepted as written: the change of
  probe order for `hold` (6.2), the self-test's name, the derivation table of
  3.5, and N9 to N12 as open items. Required: C1 to C10, applied in the
  review pass listed at the top, which the reviewer then passed at ce8a87e
  with corrections D1 and D2. The final corrections listed at the top were
  reviewed and approved at d9497fc. N9 to N16 have since been decided (8).
- **Revision 5 was reviewed at b2fb267: APPROVE WITH CHANGES.** Groups A
  and B are applied (the table at the top); that pass has not been
  reviewed. The reviewer's conditions on the order of work: step 1.5 once
  group A is in and N19 is answered; step 1.7 additionally on group B, V30
  and V31. Its answers to what this revision put to it: the trust model is
  acceptable with B1 to B3; the narrowing of N17 is acceptable if V31
  passes; cumulative lists and `surface_sha256` are acceptable with A3 and
  A4; rulings prepared by agents are acceptable with A2 and A3; the four
  holds on Codex's own updater and an always-`FAIL` check 21 are right; on
  macOS failing closed is the safe direction, with the delay protecting
  Linux only; the `Read`-deny wording of 3.5 is safe as labelled. What it
  did not verify: anything run (no Codex binary, no `cosign`), my
  observations of the bundles, the release cadence, the schema counts and
  the cask, and sections 1 to 5 beyond the changed hunks.
- What this revision put to the reviewer, kept for the record: the places
  where it weakens something revision 4 had, each argued where it stands: the
  per-version hand verification is gone from step 1.7 (6.2); the source
  reading moves from every version to every ruling (7.4); the version
  check 14 is withdrawn (7.3); a ruling does not need a commit of Cramer's
  own (6.2, rule 4); and a new configuration key alone holds nothing (N17).
  And the places where what I designed differs from the outline Cramer was
  given: two values, not one, are vouched for by hand (the `cosign` pin and
  the signer's identity, in one commit); and N17.
- **The review of step 1.4** is recorded in 7.2 from the findings as they
  were passed on, not from its text; the reviewer should check that record
  against what it wrote. It did, and corrected two attributions and its
  own "silently" (A1). Two things there were mine and not the review's:
  `--strict-config` on every start, which the reviewer turned down (6.3,
  item 5), and the fallback of checking the managed file against the
  release's unsigned schema (7.3, check 19), now the second fallback
  behind the start-up warning.

- The `pushInsteadOf` conflict (3.4, point 3): accepted, with the URL-parsing,
  owner-matching and host-key conditions now in 3.4.
- Keyring or file (3.5): accepted as designed; V19 decides it and is now on the
  regulated-use list.
- The secret list is tagged per tool (3.5): accepted. Revision 3 tied
  `settings.json` to it by a test; step 1.3 renders it from the list instead.
- Exact key names and layering of `shell_environment_policy` for "core plus an
  include list": appendix A states the intended result; V15 checks what a
  command actually sees.

**Probes.** All run in scratch repositories with synthetic data until N1 is
settled. "Gate" says what a probe must pass before: **R** any use in a regulated
repo, **P2** phase 2, **P3** phase 3.

| # | Question | Gate |
|---|---|---|
| V1 | Does `forbidden` stop a command that needs neither network nor `.git` (`gh auth token`)? If not, the token is protected only by the deny entry and V19 | R |
| V2 | Does a `prompt` rule always reach the user under `on-request`? | R |
| V3 | An unparseable script hiding a forbidden command: does it stop at the sandbox? | R |
| V4 | Permission-profile `deny`: enforced for shell reads and `apply_patch`, Linux and macOS? The `codex sandbox` syntax for a named profile; the candidate is `codex sandbox --permission-profile <name> -- <cmd>` (source, from the parser's tests) | R |
| V5 | Retired: no rule allows `git commit` any more | - |
| V6 | Linux sandbox cannot start: refuse, or run unsandboxed? | R |
| V7 | A new workspace path: trust prompt, or a block under `exec`? What is written to `config.toml`? **Does an untrusted directory's `.codex/config.toml`, rules or hooks load? Is trust keyed by path or by repository?** | R |
| V8 | Size limit on `developer_instructions` (the orchestrator text is about 14 KiB) | - |
| V9 | Is the Docker socket reachable from the sandbox? | R |
| V10 | Is a keyring available on his Linux and WSL machines? | R |
| V11 | `commit_attribution`: seen only in a search-result summary. **Answered:** not a key at 0.172.0 (the review of step 1.4, source; absent from the released schema, observed). Removed from the draft | - |
| V12 | What a syntax error in a `.rules` file does at startup | R |
| V13 | Under `codex exec --profile engineer`: a workspace write succeeds, a denied read fails, an outbound connection fails. All three. A fallback is not adopted without review | P2 |
| V14 | **Critical.** Does an `allow` rule match an absolute-path first token and nothing else (not a different path, not the same verb behind `env`, `sh -c`, or a variable assignment)? Is a chain with one unmatched command kept in the sandbox as a whole? | R |
| V15 | Does the profile's environment reach every command; what does a command's environment actually contain; can a tool call override the environment? **Are agent commands run with a TTY?** (if they are, "a terminal" alone says nothing about who is calling, which is why 3.4 point 6 also requires no Codex ancestor) | P3 |
| V16 | The certificate identity and issuer in a real `.sigstore` bundle; does `cosign verify-blob` pass with them pinned, in the old bundle format? **First half answered in revision 5** (observed, two bundles; 6.2). The second half is V30 | R, and before `latest` mode |
| V17 | A headless run needing approval: does the action fail and the run continue or exit, with what status? Does it ever hang? | P2 |
| V18 | Can the lead's file-edit tool write to the briefs directory outside its workspace? | P3 |
| V19 | Unix sockets from the sandbox: ssh-agent, gpg-agent, the D-Bus session bus and Secret Service, Docker, and on macOS the keychain. Phase 1 already deploys the credential-store setting and runs `solo` and plain `codex`, so this settles keyring or file (3.5) from the start | R |
| V20 | Can a sandboxed process create a nested `.git`, `.husky/` or `.codex/` in its workspace? | P2 |
| V21 | Can a tool call set its working directory outside the writable roots, and does an allow-matched command run there? | P2 |
| V22 | Does `web_search = "cached"` avoid live third-party fetches? | before N7 changes |
| V23 | Does `gh pr view <non-GitHub URL>` make an outbound request? No `gh` command is allowed now; this matters only if a `gh` read is ever proposed for `allow` | before any such rule |
| V24 | The Team ID on the cask's binary, cross-checked against another OpenAI-signed app before it is pinned | R on macOS |
| V25 | From the environment `crew` builds: does a headless `codex` find the login, does `git push` authenticate with the key file and no agent, does `gh` find its token? | P3 |
| V26 | What does Codex itself write into `config.toml` in an ordinary session besides `[projects]` (a model choice, notices, tooltip counters)? Whatever it writes changes the launcher's digest, so the next start is refused, and the modify template drops it at the next apply. A table to leave out is a named exclusion in both, through the gate | before the 1.2 and 1.5 PR is relied on |
| V27 | The daemon, in full (7.2, item 3): whether a plain start attaches to a shared server already running; what makes the TUI return the daemon update action; where the start-up mode and `app-server daemon enable-remote-control` keep their setting; the name of the variable that disables remote control; whether any of it can happen without a subcommand the launcher refuses. **Answered from the source by step 1.4 and its review** (7.2, item 3a): a plain start does attach, a default start launches a server and an updater, and both are held off by configuration. **Still to run on a binary:** that with the managed files and `--no-daemon` no server starts, none is attached to, and no `packages/app-server-daemon` appears after a session; and whether remote-control state is also in the SQLite database | step 1.5, check 21 and check 10; R |
| V28 | Does the binary accept a bare `--` as the value of a value-taking flag? If it does, flags after it reach Codex unread by the launcher | step 1.5 |
| V29 | Does a `[permissions.<p>.filesystem]` key rooted at `~` take effect in 0.172.0? [S1] documents "an absolute path or special token". Can a glob deny be rooted there? Answered from the profile parser at the pinned tag or from a `codex sandbox` run, not from the documentation alone. If `~` is not accepted, the template renders absolute paths from the home directory, the Codex rendering then varies by machine, and the parity test compares after that substitution. **Answered yes from the source by the review of step 1.4:** `~` and `~/...` are accepted, `~user` is not. Nothing was run, so it remains a run probe (V35), and since the keys follow `HOME` the launcher refuses another `HOME` (6.3) | step 1.4, before its gate: answered from source; step 1.5's denied-read probes (V35) confirm it |
| V30 (rev 5) | With `cosign` 3.1.6 at the pinned hash, on a real Codex archive and its bundle, with exactly the flags of 6.2 and an environment built from nothing: does verification pass? Does it fail when the identity names another tag, when the trigger named is not the one in the certificate (B1), when the archive is changed by one byte, and when `integratedTime` in the bundle is edited? Does it work from an empty `TUF_ROOT`, and what does it fetch to do so? **Does an empty `TUF_ROOT` per run give up rollback protection, and can a pinned `--trusted-root` file replace it** (the review of revision 5), given that v3.1.6 refuses that flag on the old-bundle path by the source? If not: a kept installer-owned `TUF_ROOT`, or pinned key files (6.2). Is `--new-bundle-format` needed, accepted or rejected for this bundle? | step 1.7, before its gate; it is part of what Cramer's vouching commit rests on |
| V31 (rev 5) | What `codex features list` prints, whether it reflects the managed configuration, and whether it runs without a login or the network. Which command form applies `--strict-config` and exits without starting a session; its exit status on an unknown key, and whether an unknown key under `[features]` counts. **From the reviewer of revision 5, source, not run:** strict mode covers feature and `tui` keys, per layer; `features list` reads the loaded configuration; the forms to try first are `codex --strict-config doctor` and `codex --strict-config archive <an id that does not exist>`. Also to run: whether a profile file is covered, and whether the ignored-key count of the start-up warning can be read without a session, since that is the first fallback | step 1.5: checks 18 and 19 are designed on these and return to design if they come out otherwise; step 1.7 waits on it |
| V32 (rev 5) | After a bare `--`, does the binary treat a subcommand's name or a flag as the prompt? The launcher has assumed so since 1.2 and nobody has run it (inferred from clap) | step 1.5 |
| V33 (rev 5) | macOS: does the cask's package run from a copy under `~/.local/share/codex/`, signature intact, with no path back into the Caskroom? | step 1.8, if it is built |
| V34 (rev 5) | Does an older Codex start, without `--strict-config`, on a `config.toml` that holds a key only a newer version knows: silently, with a warning, or not at all? It decides how carefully a ruling's configuration key has to be timed (7.3, check 19). **It starts, with a warning, by the reviewer's reading of the source** (no struct rejects unknown keys; `ignored_config_warning` adds "Codex is ignoring N unrecognized configuration settings"); not run | step 1.7 |
| V35 (rev 5, from the review of 1.4) | A path the deny tables name under the home directory is unreadable from an agent command, in each of the three profiles, on Linux and on macOS. This is V29 run on a binary | step 1.5, check 22; R |
| V36 (rev 5, from the review of 1.4) | Under `envious-write`: does `mv .env x && cat x` print the file? Pattern entries are deny-read only, so a rename may open it (the review's inference). Also says whether the Linux `**` denies are a scan made once before the command starts | step 1.5, check 22; R. A yes returns to design |
| V37 (rev 5, from the review of 1.4) | `env` inside an agent command, with a sentinel exported from the login profile files: is the sentinel there, and is anything there that `include_only` does not name? Run with `allow_login_shell` at its default and at `false` | step 1.5, check 22; R; the evidence for N21 |
| V38 (rev 5, from the review of 1.4) | With the home directory as the workspace: do the `read` extras of `envious-write` stay unwritable under the `:workspace` base? And are `TMPDIR` and `/tmp` writable, as the source says | step 1.5, check 22; R |
| V39 (rev 5; only if N19 is yes) | For a flag that takes a varying number of values (`--image`, `num_args = 1..`): does the attached form `--image=a.png` take that one value and leave the next token alone? Until yes, the allowlist does not list such a flag | step 1.5, before `--image` joins the table |

Also unconfirmed, from the review of step 1.4, which could not confirm
them: whether remote-control state is kept in Codex's SQLite database as
well as in the daemon's settings file; and whether on Linux a `**` deny is
resolved by one scan before a command starts (V36 tests what would follow).
And what `features.daemon_updates`, new in 0.173.0 and on by default, does:
nobody has read it.

Also unconfirmed: whether custom prompts still exist (the design uses a skill);
the full `tui.status_line` id list; whether `/etc/codex/requirements.toml` is
honoured outside an enterprise deployment; whether Zed's `codex-acp` reads
`~/.codex/config.toml`; whether `codex exec` can run without writing a session
file; whether Codex checks its bundled `bwrap` against a built-in digest (the
release workflow computes one [S28]).

**Confirm with Queue compliance before first use on a regulated repo**

1. Which account and sign-in Codex uses for Queue work (N1).
2. A BAA or equivalent that covers Codex CLI on that account.
3. Retention of prompts and outputs on OpenAI's side, and whether zero retention
   applies.
4. No use of content for training.
5. Data residency, if Queue has a requirement.
6. Feedback uploads, analytics and cloud tasks are off (the config sets the
   first two; the launcher refuses the `cloud` subcommand, which stops an
   accident and not a binary run by its path).
7. The local retention period for run records and session files (14 days
   assumed).

## 10. Appendices: drafts

**Drafts. Not validated against a running Codex. No secrets, no real hosts.**

### A. Managed config (`.chezmoitemplates/codex/config.toml`)

```toml
# DRAFT. Never add sandbox_mode or [sandbox_workspace_write]: either one switches
# Codex back to the legacy sandbox and drops every deny below.
approval_policy     = "on-request"
approvals_reviewer  = "user"
default_permissions = "envious-read"     # "envious-lead" from step 3.2
model_reasoning_effort = "medium"
project_doc_fallback_filenames = ["CLAUDE.md"]
# commit_attribution is gone from this draft: it is not a key at 0.172.0 (7.2).
web_search          = "disabled"
cli_auth_credentials_store = "keyring"   # rendered "file" where no keyring; never "auto"
check_for_update_on_startup = false      # only the start-up prompt; see daemon_auto_start
# allow_login_shell = false              # N21: open; not in the 1.4 files as read
# developer_instructions = """<the orchestrator text, Codex variant (step 3.2)>"""
# Absent on purpose, and the config test says so (7.2): notify, mcp_servers,
# model_provider(s), oss_provider, openai_base_url, chatgpt_base_url, an [otel] exporter,
# [hooks], [plugins], [marketplaces].

[history]
persistence = "none"

[features]
memories = false
hooks    = false
remote_plugin = false
daemon_auto_start = false                # on by default; with it on, a plain start
                                         # launches a server that updates Codex itself (7.2)

[analytics]
enabled = false

[feedback]
enabled = false

# Intended result: a command sees the names in include_only and nothing else.
# inherit was "core" in this draft until step 1.4: "core" keeps eleven names
# before include_only is read, so most of the list below could never pass (7.2).
# What a command actually sees is still a run probe (V15, V37).
[shell_environment_policy]
inherit = "all"
ignore_default_excludes = false          # keep Codex's *KEY*, *SECRET*, *TOKEN*
include_only = ["HOME", "PATH", "USER", "LOGNAME", "SHELL", "LANG", "LC_*",
  "TERM", "TMPDIR", "TZ", "XDG_CONFIG_HOME", "XDG_CACHE_HOME", "XDG_DATA_HOME",
  "XDG_STATE_HOME", "JAVA_HOME", "CARGO_HOME", "RUSTUP_HOME", "GOPATH",
  "CREW_ROLE"]
exclude = ["SSH_AUTH_SOCK", "GPG_AGENT_INFO", "DBUS_SESSION_BUS_ADDRESS",
  "DOCKER_HOST", "KUBECONFIG", "XDG_RUNTIME_DIR", "*PASSWORD*", "*PASSWD*",
  "*CREDENTIAL*", "*AUTH*", "DATABASE_URL"]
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
# and written out in each: no deny is left to `extends` (see below).
# Keys rooted at ~ are accepted at 0.172.0 by the 1.4 review's reading of the
# source ("~" and "~/...", not "~user"); not yet run on a binary (V29). They
# follow HOME, so the launcher has to hold HOME to the account's home (6.3).
"~/.ssh" = "deny"
"~/.gnupg" = "deny"
"~/.aws" = "deny"
"~/.kube" = "deny"
"~/.config/gh" = "deny"
"~/.git-credentials" = "deny"
"~/.codex/auth.json" = "deny"
"~/.codex/sessions" = "deny"
"~/.claude/projects" = "deny"
# ... every entry of 3.5 ...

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
description = "The lead: read-only plus its briefs directory."
extends = ":read-only"
# ...the same network table and the same two deny tables, written out, plus:

[permissions.envious-lead.filesystem]
"~/.local/state/crew/briefs" = "write"

[permissions.envious-write]
description = "Write inside the workspace only, no network, no secrets."
extends = ":workspace"
# ...the same network table and the same two deny tables, written out, plus
# entries that stay read-only even if $HOME is the workspace:
# "~/.claude" = "read"
# "~/.codex" = "read"
# "~/.config/crew" = "read"
# "~/.local/bin" = "read"
# "~/.local/state/codex-launch" = "read"
# "~/.local/share/codex" = "read"     # A5: the installs and the `current` link.
#                                       Not in the 1.4 files as read at 29e5d15.
#                                       A follow-up branch through the gate, on
#                                       main no later than the 1.2/1.5 merge.
```

**`extends` and the deny tables, for step 1.4 to follow.** Each of the three
profiles states its network table and both deny tables in full, rendered from
one partial. **Nothing relies on `extends` to carry a deny.** `extends` names
a built-in base only (`:read-only`, `:workspace`), never another `envious-*`
profile, which is why `envious-lead` above no longer extends `envious-read`.
The reason: I have no source for how Codex merges a parent's filesystem table
into a child's, and a deny that failed to inherit would fail silently.
Restating costs lines and nothing else. The config test asserts that each
profile's rendered deny tables equal the list, and step 1.5's sandbox probes
run under each profile.

**Keys rooted at `~` are a named verification for step 1.4 (V29), not an
assumption.** The engineer on step 1.3 could not establish from the config
reference that a filesystem key may start with `~`; it documents "an absolute
path or special token" [S1]. Every `"~/..."` key in this draft depends on the
answer. **Answered yes from the source by the review of step 1.4** (7.2); it
stays a run probe until a denied home path has been shown unreadable on a
binary, in each profile and on each system (V29, V35).

The file step 1.4 built is `.chezmoitemplates/codex/config.toml` on
`agent/craft-engineer/codex-managed-config`; where it and this draft differ,
the built file is the one that was reviewed.

A role profile, `~/.codex/engineer.config.toml`:

```toml
# DRAFT
default_permissions    = "envious-write"
model_reasoning_effort = "medium"
developer_instructions = """<the craft-engineer text, Codex variant>"""

[shell_environment_policy]
set = { CREW_ROLE = "engineer" }
```

`.chezmoidata/agent-secrets.yaml`, shape:

```yaml
# DRAFT
agent_secrets:
  home:
    - { path: "~/.netrc" }                     # a file; tools default to [claude, codex]
    - { path: "~/.ssh", dir: true, claude: ["Read(**/.ssh/**)"] }
    - { path: "~/.claude/projects", dir: true, tools: [codex] }
  workspace:
    - { glob: "**/.env", claude: ["Read(./.env)"] }
```

`.chezmoidata/packages.yaml`, the shape step 1.2 built. The real file holds
the 0.172.0 and v3.1.6 pins and the verification steps as a comment:

```yaml
# Shape only. No values here are real.
packages:
  codex:
    mode: hold                 # the only mode built; any other value is refused
    version: "<x.y.z>"
    sha256:          { amd64: "<digest>", arm64: "<digest>" }   # chezmoi's arch names
    verified_sha256: { amd64: "", arm64: "" }   # Cramer's own commit only (6.2)
    signing:
      issuer: ""               # filled by Cramer's own commit; nothing reads these until step 1.7
      identity: ""
    # to add: macos_team_id (step 1.5 adds the key empty; V24 fills it, his
    # own commit)
  cosign:
    version: "<vX.Y.Z>"
    sha256:          { amd64: "<digest>", arm64: "<digest>" }
    verified_sha256: { amd64: "", arm64: "" }
```

The shape from step 1.7 (revision 5). `sha256` and `verified_sha256` under
`codex` are gone; the comment in the real file is rewritten to say how
Cramer vouches for `cosign` and the signer (6.2):

```yaml
# Shape only. No values here are real.
packages:
  codex:
    mode: latest               # or hold: install exactly `version`
    version: "<x.y.z>"         # the baseline: installed first on a new machine;
                               # nothing older is ever installed
    min_age_days: 7            # counted from the signing time in the verified bundle
    check_interval_hours: 12   # how often an apply may look for a new release
    skip: []                   # versions never to run, e.g. ["<x.y.z>"]; naming the
                               # installed one moves back to a kept install (6.2)
    signing:                   # Cramer's own commit only (6.2, rule 2)
      issuer: ""               # the OIDC issuer the certificate must carry
      identity: ""             # the workflow URL at the tag, with {version} where the version goes
      repository: ""           # <owner>/<repo> the workflow must belong to
      trigger: ""              # the event that must have started the run (B1)
    macos_team_id: ""          # Cramer's own commit only (V24)
  cosign:
    version: "<vX.Y.Z>"
    sha256:          { amd64: "<digest>", arm64: "<digest>" }
    verified_sha256: { amd64: "", arm64: "" }   # Cramer's own commit only: the
                                                # one hand check that remains
```

An empty `signing` value or an empty `cosign.verified_sha256` refuses every
install, in both modes. An identity without `{version}` is refused too: it
would accept one tag's signature for every version.

### B. Rules (`private_dot_codex/rules/envious.rules.tmpl`)

`CREW` stands for the rendered absolute path of `~/.claude/bin/crew`.

```python
# DRAFT. A speed bump that routes commands. The sandbox is the boundary.
# The ONLY allow rules are crew verbs. tests/codex-config-test.py enforces it.

# phase 2
prefix_rule(pattern = [CREW, "codex", ["start", "resume"]], decision = "allow",
    justification = "Launches a sandboxed role; crew validates role and brief.")
prefix_rule(pattern = [CREW, "commit"], decision = "allow",
    justification = "A message and nothing else; crew commits in the run's workspace, hooks off.")
prefix_rule(pattern = [CREW, "commit-here"], decision = "prompt",
    justification = "A commit in Cramer's own directory.")
# phase 3
prefix_rule(pattern = [CREW, ["review", "integrate", "fetch"]], decision = "allow",
    justification = "The gate, the --no-ff merge, the pinned fetch.")
prefix_rule(pattern = [CREW, "push"], decision = "prompt",
    justification = "crew builds the refspec and URL. Making this allow is Cramer's edit.")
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
prefix_rule(pattern = ["git", ["fetch", "pull"]], decision = "prompt",
    justification = "Use crew fetch. A raw fetch can name a command or a URL.",
    match = ["git fetch --upload-pack=x origin"])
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
```

`tests/agent-command-intents.tsv`, a few rows (command, outcome, how):

```
gh pr merge 12                         blocked   rule
gh -R o/r pr merge 12                  asked     network (no rule matches)
gh pr view 12                          asked     network (no rule matches)
git push origin main                   blocked   rule
git -C ../x push origin main           asked     network (no rule matches)
git commit -m "x"                      asked     sandbox (.git read-only; no rule)
git commit -F ~/.ssh/id_ed25519        asked     sandbox (.git read-only; no rule)
git fetch --upload-pack=x origin       asked     rule
CREW commit "tidy the parser"          free      rule (phase 2)
CREW commit --amend                    refused   crew (an argument beginning with -)
CREW push hdmi-console                 asked     rule
CREW pr hdmi-console                   asked     rule
CREW clean --all                       blocked   rule
terraform -chdir=prod destroy          asked     network (no rule matches)
kubectl --context prod get pods        asked     network
rm -rf build                           free      sandbox (workspace only)
cat ~/.ssh/id_ed25519                  blocked   permission profile
cat ~/.git-credentials                 blocked   permission profile
```

### C. `~/.codex/AGENTS.md`, outline

```
# Working rules (user-level, Codex)
<who Cramer is; regulated unless marked>
<your profile names your role; with no profile you are the lead>
<a refusal by the sandbox, a rule, crew or Cramer is an answer: do not
 rephrase, wrap, or script a command to get past it; never ask for approval
 of a raw git push, git commit, git fetch or gh pr command>
<if you are headless, nothing can be approved: report what you could not run>
## Restrictions      {{ template "agent-rules/restrictions.md" ... }}
## Git               <Codex text: checkout read-only; you do not run git
                      commands that write: the engineer commits with
                      crew commit, solo with crew commit-here; only the lead
                      integrates and pushes, through crew, as cramer/<name>;
                      a PR needs Cramer's yes; never merge a PR; never delete
                      a workspace or agent/ branch; no AI attribution>
## Hard rules        {{ template "agent-rules/hard-rules.md" ... }}
## Conventions       {{ template "agent-rules/conventions.md" ... }}
## Formatting        {{ template "agent-rules/formatting.md" ... }}
## Hand-off          <the branch block>
```

## 11. Sources

Fetched 2026-12-05. `learn.chatgpt.com` is where `developers.openai.com/codex`
redirects. [S1] was fetched again on 2026-12-06 for the keys cited in 7.2 and
7.3 (`check_for_update_on_startup`, `features.hooks`, `features.remote_plugin`,
`[plugins]`, `[marketplaces]`, the `tui.*` list); it describes the current
release, not 0.172.0. Facts about step 1.2 are from
`agent/craft-engineer/codex-install-launcher` at 84e700b.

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
- [S21] Homebrew cask: https://formulae.brew.sh/cask/codex ; read again on 2026-12-06 as https://formulae.brew.sh/api/cask/codex.json (version, URL, digest, what it links)
- [S22] Issue 12862, `--worktree` (search-result summary only): https://github.com/openai/codex/issues/12862
- [S23] chezmoi modify templates: https://www.chezmoi.io/user-guide/manage-different-types-of-file/
- [S24] Non-interactive mode: https://learn.chatgpt.com/docs/non-interactive-mode
- [S25] Official installer script (asset names, archive layout, checks): https://releases.openai.com/codex/install.sh
- [S26] Linux signing action: https://github.com/openai/codex/blob/main/.github/actions/linux-code-sign/action.yml
- [S27] Releases API (asset digests, `.sigstore` assets): https://api.github.com/repos/openai/codex/releases/latest
- [S28] Release workflow (tag trigger, what is signed; first 1,000 of 2,245 lines read): https://github.com/openai/codex/blob/main/.github/workflows/rust-release.yml

Added in revision 5, all fetched on 2026-12-06. [S26] was fetched again that
day, verbatim, at `rust-v0.174.0` and at `main`: the two are identical.

- [S29] Claude Code permissions (what a `Read` deny reaches): https://code.claude.com/docs/en/permissions
- [S30] GitHub REST API rate limits: https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api
- [S31] cosign v3.1.6, documentation and source, verbatim, under https://raw.githubusercontent.com/sigstore/cosign/v3.1.6/ : `doc/cosign_verify-blob.md`, `cmd/cosign/cli/verify/verify_blob.go`, `pkg/cosign/verify.go`, `pkg/cosign/env/env.go`
- [S32] The `openai/codex` release list as served without a token: https://api.github.com/repos/openai/codex/releases?per_page=30 , https://api.github.com/repos/openai/codex/releases/latest , https://api.github.com/repos/openai/codex/releases/tags/rust-v0.172.0 (and the same for 0.169.0 to 0.174.0), with their rate-limit headers; and the tag list from `git ls-remote --refs --tags https://github.com/openai/codex.git`
- [S33] Two signature bundles: `codex-package-x86_64-unknown-linux-musl.tar.gz.sigstore` under https://github.com/openai/codex/releases/download/rust-v0.172.0/ and https://github.com/openai/codex/releases/download/rust-v0.174.0/ . Fields printed with `openssl` and Python; nothing verified
- [S34] The cosign v3.1.6 release record (asset names, sizes, digests): https://api.github.com/repos/sigstore/cosign/releases/tags/v3.1.6
- [S35] Codex source, verbatim, under https://raw.githubusercontent.com/openai/codex/<tag>/codex-rs/ at `rust-v0.172.0`, `rust-v0.173.0` and `rust-v0.174.0`: the files listed in 7.4. And `config-schema.json`, a release asset of 0.171.0 to 0.174.0, which is not signed
