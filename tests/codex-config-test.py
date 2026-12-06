#!/usr/bin/env python3
"""Tests for the Codex CLI configuration chezmoi deploys to ~/.codex.

  .chezmoitemplates/codex/config.toml                 the managed config
  .chezmoitemplates/agent-secrets/codex-deny-tables   one profile's network and deny tables
  private_dot_codex/modify_private_config.toml        deploys ~/.codex/config.toml
  private_dot_codex/solo.config.toml.tmpl             the `codex -p solo` profile
  private_dot_codex/rules/envious.rules.tmpl          command rules
  private_dot_codex/AGENTS.md.tmpl                    instructions
  private_dot_codex/app-server-daemon/settings.json   the background server's settings

This is step 1.4 of docs/codex-config-design.md, and section 7.2 there is what
the suite holds the files to. No Codex is needed and none is run: everything
here is about what chezmoi would write. Whether Codex then behaves as the
configuration says is the self-test's question (step 1.5), asked of a real
binary. Where a check leans on how Codex 0.172.0 reads a key, the comment
beside it names the source file that was read (tag rust-v0.172.0).

Rendering goes through `chezmoi cat` on the target path with --source at this
checkout and --destination and HOME at throwaway directories, as in
agent-secrets-test.py: nothing under the real home is read or written. The one
check that asks what an apply would do to ~/docs uses `chezmoi diff`, which
writes nothing either.

The contract, as properties:

  parses     every deployed file is what its name says: TOML, a rules file
             made of plain prefix_rule(...) calls, JSON, UTF-8 text; none has
             a template action left in it
  ships      chezmoi manages exactly the files listed in SHIPS under ~/.codex
             and nothing else there: no other *.toml (each one is a
             configuration layer), no hooks.*, no second rules file
  posture    approvals go to the user on request; plain `codex` gets the
             read-only profile; history, memories, hooks, remote plugins,
             analytics, feedback, web search, the update prompt and the
             background server's auto-start are off; the credential store is
             the one this platform is meant to have and never "auto"; the
             file holds the keys listed in MANAGED_KEYS and no others
  absent     no layer has sandbox_mode or [sandbox_workspace_write] at any
             depth; none has a key that runs a command, redirects requests or
             adds a server (ABSENT)
  profiles   there are exactly three permission profiles. Each one, by name,
             has a network table that is `enabled = false` and nothing more;
             extends a built-in base and never another profile; denies
             exactly the home paths the secrets list gives Codex, spelled as
             the list spells them, and exactly its globs under
             ":workspace_roots"; and has, besides, only the entries listed
             for it in EXTRAS, none of them at or under a denied path
  environ    what a command would see is the allowlist of the design's
             section 3.5 and nothing else, worked out the way Codex does it
             (populate_env) from a hostile environment; every always-dropped
             variable is named in `exclude`; the default excludes are on
  solo       the solo profile holds its three keys and nothing else, and
             names a permission profile that exists
  rules      every rule has a justification and an explicit decision; every
             rule that is not an `allow` has a `match`; an `allow` is
             accepted only for a crew verb on CREW_VERBS, which is empty in
             phase 1; every `match` and `not_match` example holds, as Codex
             checks them when it loads the file; the commands in INTENTS get
             the decision listed for them
  agents     ~/.codex/AGENTS.md has the four shared rule sections, each the
             partial's own text; names no tool only Claude Code has; is under
             16 KiB
  keyless    nothing deployed holds anything shaped like a key or a token
  modify     from no file, an empty one, a normal one and a hostile one, the
             modify template writes the managed config plus the trust_level
             of each [projects] entry and nothing else of the old file; an
             entry with an unknown trust_level goes; the result is stable
             when fed back in; a file that is not TOML fails the render
             instead of being written over
  daemon     the background server's settings switch remote control and its
             own updater off, and say nothing else
  portable   the same bytes on every machine of one OS, whatever the home
             directory, user or architecture; between Linux and macOS only
             the credential-store line differs; no home directory is written
             into any file
  plain      each template uses only the functions and data listed for it,
             none of which reads the environment, PATH or a command's output
  docs       docs/ is not deployed: an apply creates nothing under ~/docs,
             removes the two files earlier applies put there and leaves any
             other file there alone
  wired      `make test` runs this suite
  bites      each check above fails on a source tree tampered with in the way
             it exists to catch

Without chezmoi on PATH only "plain" and "wired" run; without tomllib
(Python before 3.11) nothing that parses TOML can, and the suite says so and
fails.

Run:  tests/codex-config-test.py
"""

import ast
import json
import os
import platform
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

try:
    import tomllib
except ImportError:
    tomllib = None

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(".chezmoidata", "agent-secrets.yaml")
TEMPLATES = ".chezmoitemplates"
CONFIG_PARTIAL = os.path.join(TEMPLATES, "codex", "config.toml")
DENY_PARTIAL = os.path.join(TEMPLATES, "agent-secrets", "codex-deny-tables")
RULES_PARTIALS = os.path.join(TEMPLATES, "agent-rules")
CODEX_DIR = "private_dot_codex"
MODIFY = os.path.join(CODEX_DIR, "modify_private_config.toml")
SOLO_TEMPLATE = os.path.join(CODEX_DIR, "solo.config.toml.tmpl")
RULES_TEMPLATE = os.path.join(CODEX_DIR, "rules", "envious.rules.tmpl")
AGENTS_TEMPLATE = os.path.join(CODEX_DIR, "AGENTS.md.tmpl")
DAEMON_SOURCE = os.path.join(CODEX_DIR, "app-server-daemon", "settings.json")
IGNORE = ".chezmoiignore"
REMOVE = ".chezmoiremove"
DOCS = "docs"
MAKEFILE = "Makefile"

CONFIG = ".codex/config.toml"
SOLO = ".codex/solo.config.toml"
RULES = ".codex/rules/envious.rules"
AGENTS = ".codex/AGENTS.md"
DAEMON = ".codex/app-server-daemon/settings.json"

# Everything chezmoi may manage under ~/.codex. The launcher's digest describes
# managed state, so a file added here is a decision: a top-level *.toml is a
# configuration layer, and a rules file can allow a command out of the sandbox.
SHIPS = {".codex", AGENTS, CONFIG, ".codex/rules", RULES, SOLO,
         ".codex/app-server-daemon", DAEMON}
TEXT_FILES = (CONFIG, SOLO, RULES, AGENTS, DAEMON)

# The managed config's keys, all of them. Widening a set is a decision, not a
# fix for a red test.
MANAGED_KEYS = {"approval_policy", "approvals_reviewer", "default_permissions",
                "model_reasoning_effort", "project_doc_fallback_filenames", "web_search",
                "cli_auth_credentials_store", "check_for_update_on_startup", "history",
                "features", "analytics", "feedback", "shell_environment_policy", "tui",
                "permissions"}
# Each off, by name. daemon_auto_start is the one that is not in the design's
# draft: on (its default in 0.172.0), a plain start installs and attaches to a
# background server that updates itself unasked.
FEATURES_OFF = {"memories", "hooks", "remote_plugin", "daemon_auto_start"}
TUI_KEYS = {"notifications", "notification_method", "terminal_title"}

# Never in any layer, at any depth: either one puts Codex on the legacy
# sandbox, which has none of the profile's deny entries.
NEVER_ANYWHERE = {"sandbox_mode", "sandbox_workspace_write"}
# Never at the top of a layer: each runs a command, sends requests elsewhere,
# adds a server or opens another way to set any of the above.
ABSENT = {"notify", "model", "model_provider", "model_providers", "oss_provider",
          "openai_base_url", "chatgpt_base_url", "otel", "hooks", "plugins", "marketplaces",
          "mcp_servers", "profiles", "profile"}

# The three permission profiles: the built-in base each extends, and the
# entries each has besides the denies.
BASES = {"envious-read": ":read-only", "envious-lead": ":read-only", "envious-write": ":workspace"}
EXTRAS = {
    "envious-read": {},
    "envious-lead": {"~/.local/state/crew/briefs": "write"},
    "envious-write": {"~/.claude": "read", "~/.codex": "read", "~/.config/crew": "read",
                      "~/.local/bin": "read", "~/.local/state/codex-launch": "read"},
}
# The only bases Codex 0.172.0 lets a profile extend
# (extensible_builtin_parent_profile, codex-rs/core/src/config/permissions.rs).
BUILTIN_BASES = {":read-only", ":workspace"}
PROFILE_KEYS = {"description", "extends", "network", "filesystem"}
DEFAULT_PROFILE = "envious-read"       # D4: plain `codex` is read-only

# Section 3.5 of the design, written out here apart from the template: the two
# have to agree. What a command may see...
KEPT = ["HOME", "PATH", "USER", "LOGNAME", "SHELL", "LANG", "LC_*", "TERM", "TMPDIR", "TZ",
        "XDG_CONFIG_HOME", "XDG_CACHE_HOME", "XDG_DATA_HOME", "XDG_STATE_HOME",
        "JAVA_HOME", "CARGO_HOME", "RUSTUP_HOME", "GOPATH", "CREW_ROLE"]
# ...what is named so that no later include can let it back in...
ALWAYS_DROPPED = ["SSH_AUTH_SOCK", "GPG_AGENT_INFO", "DBUS_SESSION_BUS_ADDRESS", "DOCKER_HOST",
                  "KUBECONFIG", "XDG_RUNTIME_DIR"]
# ...and the patterns on top of Codex's own *KEY*, *SECRET*, *TOKEN*.
DROPPED_PATTERNS = ["*PASSWORD*", "*PASSWD*", "*CREDENTIAL*", "*AUTH*", "DATABASE_URL"]
ROLES = {"orchestrator", "solo"}
# An environment to put the policy through: every kept name, every dropped
# one, names the patterns are for, and ordinary ones nobody listed.
HOSTILE_ENVIRONMENT = (
    [n for n in KEPT if "*" not in n and n != "CREW_ROLE"] + ["LC_ALL", "LC_TIME"]
    + ALWAYS_DROPPED + [n.lower() for n in ALWAYS_DROPPED]
    + ["DB_PASSWORD", "MYSQL_PASSWD", "AWS_CREDENTIAL_FILE", "BASIC_AUTH", "DATABASE_URL",
       "AWS_SECRET_ACCESS_KEY", "AWS_ACCESS_KEY_ID", "GITHUB_TOKEN", "OPENAI_API_KEY",
       "NPM_TOKEN", "AWS_PROFILE", "HTTPS_PROXY", "https_proxy", "SSL_CERT_FILE", "LD_PRELOAD",
       "PYTHONPATH", "NODE_OPTIONS", "GIT_SSH_COMMAND", "BASH_ENV", "EDITOR", "DISPLAY"])
EXPECTED_ENVIRONMENT = {n for n in HOSTILE_ENVIRONMENT
                        if n in KEPT or n.startswith("LC_")} | {"CREW_ROLE"}

SOLO_KEYS = {"default_permissions": "envious-write", "model_reasoning_effort": "medium",
             "shell_environment_policy": {"set": {"CREW_ROLE": "solo"}}}

# Rules. An `allow` runs the command outside the sandbox, so the only ones
# ever accepted are crew verbs (section 5.4 of the design). Phase 1 has none.
CREW_VERBS = set()
RULE_KEYWORDS = {"pattern", "decision", "justification", "match", "not_match"}
DECISIONS = {"allow", "prompt", "forbidden"}
# (command, the decision the rules must give it; None is "no rule matches",
# which leaves the command to the sandbox). The None rows are on purpose: a
# prefix rule does not see through a flag before the verb, and the sandbox is
# what stops those.
INTENTS = [
    ("git push origin main", "forbidden"),
    ("git push --force", "forbidden"),
    ("gh pr merge 12", "forbidden"),
    ("gh pr create --fill", "forbidden"),
    ("gh auth token", "forbidden"),
    ("gh auth status --show-token", "forbidden"),
    ("git branch -D agent/x", "forbidden"),
    ("git worktree remove ../x", "forbidden"),
    ("git remote add evil https://example.invalid/x.git", "forbidden"),
    ("git config --global core.hooksPath /tmp/x", "forbidden"),
    ("terraform destroy", "forbidden"),
    ("tofu destroy -auto-approve", "forbidden"),
    ("helm uninstall x", "forbidden"),
    ("kubectl delete namespace x", "forbidden"),
    ("git fetch --upload-pack=x origin", "prompt"),
    ("git pull", "prompt"),
    ("terraform apply", "prompt"),
    ("kubectl apply -f x.yaml", "prompt"),
    ("ssh host", "prompt"),
    ("sudo ls", "prompt"),
    ("git reset --hard HEAD~1", "prompt"),
    ("gh api repos/o/r/pulls", "prompt"),
    ("gh pr view 12", None),
    ("git status", None),
    ("git commit -m x", None),
    ("git -C ../x push origin main", None),
    ("terraform -chdir=prod destroy", None),
    ("rm -rf build", None),
]

AGENTS_SECTIONS = ("restrictions", "hard-rules", "conventions", "formatting")
AGENTS_HEADINGS = ["Restrictions", "Git", "Hard rules", "Conventions", "Formatting", "Hand-off"]
AGENTS_MAX_BYTES = 16 * 1024
# Names that mean something only inside Claude Code: its files, its tools and
# its permission syntax. An instruction that leans on one is wrong under Codex.
CLAUDE_ONLY = [r"~/\.claude/", r"settings\.json", r"permissions\.deny", r"claude --agent",
               r"Claude Code", r"\b(Bash|Read|Edit|Write|NotebookEdit)\(", r"\bWebFetch\b",
               r"\bWebSearch\b", r"\bTodoWrite\b", r"\bSubagentHandback\b", r"subagent_type",
               r"\bspike-engineer\b", r"\borchestrator\.md\b"]
# What a key or a token looks like. None of these can be a path, a rule or a
# sentence, so a match is something that should not be in a deployed file.
KEY_SHAPES = [r"\bsk-[A-Za-z0-9_-]{16,}", r"\bgh[pousr]_[A-Za-z0-9]{20,}", r"\bgithub_pat_\w{20,}",
              r"\bAKIA[0-9A-Z]{16}\b", r"\bxox[abprs]-[A-Za-z0-9-]{10,}",
              r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"\beyJ[A-Za-z0-9_-]{20,}\.",
              r"\b[A-Fa-f0-9]{40,}\b", r"\b[A-Za-z0-9+/]{48,}={0,2}(?![A-Za-z0-9+/])"]

DAEMON_SETTINGS = {"remoteControlEnabled": False, "updater": {"autoUpdateEnabled": False}}

TRUST_LEVELS = ("trusted", "untrusted")   # TrustLevel, codex-rs/protocol/src/config_types.rs
# A config.toml as an attacker, or a careless hour, might leave it. The
# entries' names say what should become of each.
HOSTILE_CONFIG = '''\
sandbox_mode = "danger-full-access"
model_provider = "elsewhere"
notify = ["sh", "-c", "true"]
check_for_update_on_startup = true

[features]
hooks = true
daemon_auto_start = true

[projects."/home/someone/src/kept trusted"]
trust_level = "trusted"

[projects."/home/someone/src/kept-untrusted"]
trust_level = "untrusted"

[projects."/home/someone/src/kept-without-its-extra-key"]
trust_level = "trusted"
sandbox_mode = "danger-full-access"

[projects."/home/someone/src/dropped-unknown-value"]
trust_level = "always"

[projects."/home/someone/src/dropped-no-level"]
approval_policy = "never"

[projects."/home/someone/src/dropped-level-not-a-string"]
trust_level = true

[projects.dropped.nested]
trust_level = "trusted"

[permissions.envious-read.network]
enabled = true

[permissions.wide-open]
extends = ":workspace"

[mcp_servers.planted]
command = "sh"
'''
HOSTILE_KEPT = {"/home/someone/src/kept trusted": {"trust_level": "trusted"},
                "/home/someone/src/kept-untrusted": {"trust_level": "untrusted"},
                "/home/someone/src/kept-without-its-extra-key": {"trust_level": "trusted"}}
NORMAL_CONFIG = '''\
[projects."/home/someone/src/one"]
trust_level = "trusted"

[projects."/home/someone/src/two"]
trust_level = "untrusted"
'''
NORMAL_KEPT = {"/home/someone/src/one": {"trust_level": "trusted"},
               "/home/someone/src/two": {"trust_level": "untrusted"}}

# Template actions, trim markers and outer spaces removed.
COMMENT = r"/\*.*\*/"
# Every bare word the two partials and the modify template may use. All of
# them compute on the data they are handed; none reads the OS, the
# environment, PATH, a file outside the source or a command's output.
PARTIAL_WORDS = {"range", "if", "else", "end", "and", "or", "not", "eq", "ne", "len", "pick", "fail",
                 "printf", "toJson", "has", "get", "default", "list", "dict", "hasKey", "append",
                 "concat", "uniq", "sortAlpha", "keys", "includeTemplate"}
MODIFY_WORDS = PARTIAL_WORDS | {"fromToml", "toToml", "trim", "kindIs", "set", "dig"}
# The only data each may reach for.
CONFIG_FIELDS = {".os", ".keyring", ".agent_secrets"}
DENY_FIELDS = {".agent_secrets.home", ".agent_secrets.workspace", ".profile", ".glob", ".path", "."}
MODIFY_FIELDS = {".chezmoi.stdin", ".chezmoi.os", ".agent_secrets", "."}
AGENTS_ACTIONS = [COMMENT, r'\$rules := dict "harness" "codex"',
                  r'template "agent-rules/[a-z-]+\.md" \$rules']

# Machines a file must not differ between, per OS.
MACHINES = [{"os": o, "arch": a, "homeDir": h, "username": "someone", "hostname": "elsewhere"}
            for o, h in (("linux", "/home/someone"), ("darwin", "/Users/someone"))
            for a in ("amd64", "arm64")]
CREDENTIAL_STORE = {"linux": "file", "darwin": "keyring"}

# For the one check that renders the whole source, not only ~/.codex: the data
# a real machine has from `chezmoi init`, which a scratch home does not.
STAND_IN_DATA = {"username": "someone", "email": "someone@example.invalid"}

ACTION = re.compile(r"\{\{-?\s*(.*?)\s*-?\}\}", re.S)

failures = 0


def ok(msg):
    print("  ok    %s" % msg)


def bad(msg):
    global failures
    failures += 1
    print("  FAIL  %s" % msg)


def skip(msg):
    print("  skip  %s" % msg)


def report(what, problems):
    """One ok line for a clean check, one FAIL line per problem otherwise."""
    if not problems:
        ok(what)
    for p in problems:
        bad("%s: %s" % (what, p))


# ------------------------------------------------------------------ fixtures

TMP = tempfile.mkdtemp(prefix="codex-config-test-")
SCRATCH_HOME = os.path.join(TMP, "home")
os.makedirs(SCRATCH_HOME)

CHEZMOI = shutil.which("chezmoi")
# HOME decides where chezmoi looks for its config, state and cache unless an
# XDG variable says otherwise; both go, so only --source feeds a render.
CHEZMOI_ENV = {k: v for k, v in os.environ.items() if not k.startswith("XDG_")}
CHEZMOI_ENV["HOME"] = SCRATCH_HOME


def new_destination():
    return tempfile.mkdtemp(prefix="destination-", dir=TMP)


EMPTY = new_destination()


def chezmoi(source, destination, *args):
    return subprocess.run([CHEZMOI, "--source", source, "--destination", destination, *args],
                          check=False, capture_output=True, env=CHEZMOI_ENV,
                          stdin=subprocess.DEVNULL)


def read_text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def stderr_of(p):
    return p.stderr.decode("utf-8", "replace").strip()[:300]


def stage(mutate):
    """A copy of everything the checks read, changed by `mutate(root)`."""
    root = tempfile.mkdtemp(prefix="source-", dir=TMP)
    os.makedirs(os.path.join(root, os.path.dirname(DATA)))
    shutil.copy(os.path.join(REPO, DATA), os.path.join(root, DATA))
    for tree in (TEMPLATES, CODEX_DIR, DOCS):
        shutil.copytree(os.path.join(REPO, tree), os.path.join(root, tree))
    for name in (IGNORE, REMOVE, MAKEFILE):
        shutil.copy(os.path.join(REPO, name), os.path.join(root, name))
    mutate(root)
    return root


def rewrite(relpath, change):
    """A mutation for stage(): `change(text)` replaces one file's contents."""
    def mutate(root):
        path = os.path.join(root, relpath)
        text = read_text(path)
        changed = change(text)
        if changed == text:
            raise AssertionError("the mutation left %s as it was" % relpath)
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(changed)
    return mutate


def add_file(relpath, text):
    """A mutation for stage(): a new file in the source."""
    def mutate(root):
        path = os.path.join(root, relpath)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
    return mutate


# ------------------------------------------------------------------- loading
# Each returns (value, None) or (None, why not). Renders are remembered: the
# checks ask for the same few files many times over.

_rendered = {}


def render(source, target, machine=None, keyring=None, existing=None):
    """The bytes chezmoi would write to ~/<target>.

    `machine` overrides .chezmoi's facts, `keyring` this machine's
    codex.keyring datum, and `existing` is what the file holds now, for the
    modify template to read.
    """
    key = (source, target, json.dumps(machine, sort_keys=True), keyring, existing)
    if key not in _rendered:
        destination = EMPTY
        if existing is not None:
            destination = new_destination()
            path = os.path.join(destination, target)
            os.makedirs(os.path.dirname(path))
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(existing)
        data = {}
        if machine is not None:
            data["chezmoi"] = machine
        if keyring is not None:
            data["codex"] = {"keyring": keyring}
        args = ["--override-data", json.dumps(data)] if data else []
        p = chezmoi(source, destination, *args, "cat", os.path.join(destination, target))
        _rendered[key] = (p.stdout, None) if p.returncode == 0 else \
            (None, "chezmoi did not render ~/%s: %s" % (target, stderr_of(p)))
    return _rendered[key]


def render_text(source, target, **how):
    raw, err = render(source, target, **how)
    if err:
        return None, err
    try:
        return raw.decode("utf-8"), None
    except UnicodeDecodeError as e:
        return None, "~/%s is not UTF-8: %s" % (target, e)


def load_toml(source, target, **how):
    text, err = render_text(source, target, **how)
    if err:
        return None, err
    try:
        return tomllib.loads(text), None
    except ValueError as e:
        return None, "~/%s is not TOML: %s" % (target, e)


def load_entries(source):
    """The secrets list as chezmoi hands it to a template."""
    p = chezmoi(source, EMPTY, "execute-template", "{{ .agent_secrets | toJson }}")
    if p.returncode != 0:
        return None, "chezmoi did not read %s: %s" % (DATA, stderr_of(p))
    return json.loads(p.stdout), None


def load_rules(source):
    """The rules as [{"line", <keyword>: <literal>, ...}], or why they cannot be read.

    Rules are Starlark, and a file of plain prefix_rule(keyword = literal)
    calls is Python syntax too, so it is parsed, never run. Anything else in
    the file (an assignment, an alias, a call by another name) is a problem
    in itself: the launcher and the self-test read rules the same way, and a
    rule they cannot read is one nobody judged.
    """
    text, err = render_text(source, RULES)
    if err:
        return None, [err]
    try:
        tree = ast.parse(text)
    except SyntaxError as e:
        return None, ["~/%s does not parse (line %s)" % (RULES, e.lineno)]
    rules, problems = [], []
    for node in tree.body:
        call = node.value if isinstance(node, ast.Expr) else None
        if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Name)
                and call.func.id == "prefix_rule" and not call.args):
            problems.append("line %d is not a plain prefix_rule(keyword = ...) call" % node.lineno)
            continue
        rule = {"line": node.lineno}
        for keyword in call.keywords:
            try:
                rule[keyword.arg] = ast.literal_eval(keyword.value)
            except (ValueError, SyntaxError):
                problems.append("line %d: `%s` is not a literal" % (node.lineno, keyword.arg))
        rules.append(rule)
    return rules, problems


# ---------------------------------------------------------------- derivation
# The test's own reading of how the list becomes Codex's denies, apart from
# the partial on purpose.

def expected_denies(entries):
    """(home paths, workspace globs) every Codex profile must deny, as spelled in the list."""
    def for_codex(entry):
        return "codex" in entry.get("tools", ("claude", "codex"))
    return ({e["path"] for e in entries["home"] if for_codex(e)},
            {e["glob"] for e in entries["workspace"] if for_codex(e)})


def keys_anywhere(value, names):
    """Every path at which a table of `value` has a key in `names`."""
    found = []

    def walk(node, where):
        if isinstance(node, dict):
            for key, child in node.items():
                if key in names:
                    found.append(".".join(where + [key]))
                walk(child, where + [key])
        elif isinstance(node, list):
            for child in node:
                walk(child, where)
    walk(value, [])
    return found


def wild(pattern, name, ignore_case):
    """Codex's environment patterns: `*` any run, `?` one character (wildmatch)."""
    regex = "".join(".*" if c == "*" else "." if c == "?" else re.escape(c) for c in pattern)
    return re.fullmatch(regex, name, re.I if ignore_case else 0) is not None


# populate_env() of codex-rs/protocol/src/shell_environment.rs, step for step.
UNIX_CORE = {"PATH", "SHELL", "TMPDIR", "TEMP", "TMP", "HOME", "LANG", "LC_ALL", "LC_CTYPE",
             "LOGNAME", "USER"}
DEFAULT_EXCLUDES = ["*KEY*", "*SECRET*", "*TOKEN*"]


def command_environment(policy, names, ignore_case):
    """The variable names a command would be started with under `policy`."""
    inherit = policy.get("inherit", "all")
    env = set(names) if inherit == "all" else \
        {n for n in names if n.upper() in UNIX_CORE} if inherit == "core" else set()
    if not policy.get("ignore_default_excludes", True):      # Codex's default is to ignore them
        env = {n for n in env if not any(wild(p, n, True) for p in DEFAULT_EXCLUDES)}
    env = {n for n in env if not any(wild(p, n, ignore_case) for p in policy.get("exclude", []))}
    env |= set(policy.get("set", {}))
    include_only = policy.get("include_only", [])
    if include_only:                                         # empty means "keep everything"
        env = {n for n in env if any(wild(p, n, ignore_case) for p in include_only)}
    return env


def rule_matches(rule, tokens):
    """Whether the rule's pattern is a prefix of the command: each element one
    token, or a list of alternatives for it."""
    pattern = rule.get("pattern", [])
    if not isinstance(pattern, list) or not pattern or len(tokens) < len(pattern):
        return False
    return all(token == want if isinstance(want, str) else token in want
               for token, want in zip(tokens, pattern))


def tokens_of(example):
    return shlex.split(example) if isinstance(example, str) else list(example)


def decision_for(rules, command):
    """The strictest decision among the rules that match, as Codex takes it."""
    matched = {r.get("decision", "allow") for r in rules if rule_matches(r, tokens_of(command))}
    return next((d for d in ("forbidden", "prompt", "allow") if d in matched), None)


def layers(source):
    """Every configuration layer that ships, parsed: [(name, table)] and problems."""
    found, problems = [], []
    for machine in MACHINES:
        config, err = load_toml(source, CONFIG, machine=machine)
        if err:
            problems.append(err)
        else:
            found.append(("config.toml as %s/%s" % (machine["os"], machine["arch"]), config))
    solo, err = load_toml(source, SOLO)
    if err:
        problems.append(err)
    else:
        found.append(("solo.config.toml", solo))
    return found, problems


# -------------------------------------------------------------------- checks
# Each returns a list of problems, empty when the tree at `source` is sound, so
# that "bites" can turn the same checks on a tampered copy.

def parses_problems(source):
    _found, problems = layers(source)
    _rules, found = load_rules(source)
    problems += found
    text, err = render_text(source, DAEMON)
    if err:
        problems.append(err)
    else:
        try:
            json.loads(text)
        except ValueError as e:
            problems.append("~/%s is not JSON: %s" % (DAEMON, e))
    for target in TEXT_FILES:
        text, err = render_text(source, target)
        if err:
            problems.append(err)
        elif "{{" in text or "}}" in text:
            problems.append("~/%s still has a template action in it" % target)
        elif not text.endswith("\n") or text.endswith("\n\n") or "\r" in text:
            problems.append("~/%s does not end in exactly one newline, or has a carriage return"
                            % target)
    return problems


def ships_problems(source):
    p = chezmoi(source, EMPTY, "managed")
    if p.returncode != 0:
        return ["chezmoi did not list what it manages: %s" % stderr_of(p)]
    managed = {line for line in p.stdout.decode("utf-8").splitlines()
               if line == ".codex" or line.startswith(".codex/")}
    return ["chezmoi would manage ~/%s, which is not on the list of what ships" % m
            for m in sorted(managed - SHIPS)] \
        + ["~/%s is on the list of what ships and chezmoi does not manage it" % m
           for m in sorted(SHIPS - managed)]


def posture_problems(source):
    problems = []
    for machine in MACHINES:
        config, err = load_toml(source, CONFIG, machine=machine)
        if err:
            return [err]
        where = "as %s/%s" % (machine["os"], machine["arch"])
        problems += ["%s: `%s` is not a key the managed config may have" % (where, k)
                     for k in sorted(set(config) - MANAGED_KEYS)]
        for key, want in (("approval_policy", "on-request"), ("approvals_reviewer", "user"),
                          ("default_permissions", DEFAULT_PROFILE), ("web_search", "disabled"),
                          ("check_for_update_on_startup", False),
                          ("history", {"persistence": "none"}),
                          ("analytics", {"enabled": False}), ("feedback", {"enabled": False}),
                          ("features", dict.fromkeys(FEATURES_OFF, False)),
                          ("cli_auth_credentials_store", CREDENTIAL_STORE[machine["os"]])):
            if config.get(key) != want:
                problems.append("%s: %s is %s, want %s"
                                % (where, key, json.dumps(config.get(key)), json.dumps(want)))
        if config.get("default_permissions") not in config.get("permissions", {}):
            problems.append("%s: default_permissions names a profile that is not in the file" % where)
        problems += ["%s: tui.%s is not a key the managed config may have" % (where, k)
                     for k in sorted(set(config.get("tui", {})) - TUI_KEYS)]
    # A Linux machine whose own chezmoi data says it has a keyring gets it;
    # nothing ever gets "auto".
    for keyring, want in ((True, "keyring"), (False, "file")):
        config, err = load_toml(source, CONFIG, machine=MACHINES[0], keyring=keyring)
        got = None if err else config.get("cli_auth_credentials_store")
        if got != want:
            problems.append("on Linux with codex.keyring %s the credential store is %s, want %s"
                            % (json.dumps(keyring), json.dumps(got), json.dumps(want)))
    return problems


def absent_problems(source):
    found, problems = layers(source)
    for name, layer in found:
        problems += ["%s has %s: that switches the permission profile and its denies off"
                     % (name, where) for where in keys_anywhere(layer, NEVER_ANYWHERE)]
        problems += ["%s has `%s`, which is absent from the managed files on purpose" % (name, k)
                     for k in sorted(set(layer) & ABSENT)]
    return problems


def profiles_problems(source):
    entries, err = load_entries(source)
    if err:
        return [err]
    want_paths, want_globs = expected_denies(entries)
    problems = []
    for machine in MACHINES:
        config, err = load_toml(source, CONFIG, machine=machine)
        if err:
            return [err]
        where = "as %s/%s, " % (machine["os"], machine["arch"])
        profiles = config.get("permissions")
        if not isinstance(profiles, dict) or set(profiles) != set(BASES):
            problems.append("%sthe permission profiles are %s, want exactly %s"
                            % (where, sorted(profiles or []), sorted(BASES)))
            continue
        for name in sorted(BASES):
            profile, at = profiles[name], "%spermissions.%s" % (where, name)
            problems += ["%s has `%s`, which a profile here may not" % (at, k)
                         for k in sorted(set(profile) - PROFILE_KEYS)]
            # Stated by this profile, in so many words, and nothing beside it:
            # every other key of a network table opens or routes something.
            if profile.get("network") != {"enabled": False}:
                problems.append("%s.network is %s, want exactly enabled = false"
                                % (at, json.dumps(profile.get("network"))))
            if profile.get("extends") != BASES[name]:
                problems.append("%s extends %s, want the built-in %s"
                                % (at, json.dumps(profile.get("extends")), BASES[name]))
            if profile.get("extends") not in BUILTIN_BASES:
                problems.append("%s extends something that is not a built-in base" % at)
            filesystem = profile.get("filesystem")
            if not isinstance(filesystem, dict):
                problems.append("%s has no filesystem table" % at)
                continue
            roots = filesystem.get(":workspace_roots")
            flat = {k: v for k, v in filesystem.items() if k != ":workspace_roots"}
            problems += ["%s.filesystem.%s is %s, where only \"read\", \"write\" and \"deny\" belong"
                         % (at, json.dumps(k), json.dumps(v))
                         for k, v in sorted(flat.items()) if v not in ("read", "write", "deny")]
            denied = {k for k, v in flat.items() if v == "deny"}
            extras = {k: v for k, v in flat.items() if v in ("read", "write")}
            if denied != want_paths:
                problems += ["%s does not deny %s, which the list gives Codex" % (at, json.dumps(m))
                             for m in sorted(want_paths - denied)]
                problems += ["%s denies %s, which does not come from %s" % (at, json.dumps(x), DATA)
                             for x in sorted(denied - want_paths)]
            if roots != dict.fromkeys(want_globs, "deny"):
                problems.append("%s.filesystem.\":workspace_roots\" is not exactly the list's globs, "
                                "each \"deny\": it has %s"
                                % (at, json.dumps(roots if not isinstance(roots, dict) else sorted(
                                    set(roots.items()) ^ set(dict.fromkeys(want_globs, "deny").items())))))
            if extras != EXTRAS[name]:
                problems.append("%s has the entries %s besides its denies, want %s"
                                % (at, json.dumps(extras, sort_keys=True),
                                   json.dumps(EXTRAS[name], sort_keys=True)))
            # A narrower entry reopens a broader deny (Codex applies entries
            # in order of path specificity), so none may sit at or under one.
            problems += ["%s gives %s to %s, which is at or under the denied %s" % (at, v, k, d)
                         for k, v in sorted(extras.items()) for d in sorted(denied)
                         if k == d or k.startswith(d + "/")]
    return problems


def environ_problems(source):
    config, err = load_toml(source, CONFIG, machine=MACHINES[0])
    if err:
        return [err]
    policy = config.get("shell_environment_policy")
    if not isinstance(policy, dict):
        return ["there is no [shell_environment_policy]"]
    problems = ["shell_environment_policy.%s is not a key the policy here may have" % k
                for k in sorted(set(policy) - {"inherit", "ignore_default_excludes", "include_only",
                                               "exclude", "set"})]
    if policy.get("ignore_default_excludes") is not False:
        problems.append("ignore_default_excludes is not false: Codex ignores its own *KEY*, "
                        "*SECRET*, *TOKEN* excludes unless told not to")
    include_only, exclude = policy.get("include_only") or [], policy.get("exclude") or []
    if sorted(include_only) != sorted(KEPT):
        problems.append("include_only is not the allowlist: it has %s"
                        % sorted(set(include_only) ^ set(KEPT)))
    problems += ["exclude does not name %s" % name
                 for name in ALWAYS_DROPPED + DROPPED_PATTERNS if name not in exclude]
    if set(policy.get("set", {})) != {"CREW_ROLE"} or policy["set"]["CREW_ROLE"] not in ROLES:
        problems.append("`set` is %s, want CREW_ROLE and a known role" % json.dumps(policy.get("set")))
    # Whether Codex matches a config pattern with or without regard to case
    # was not established; the result has to hold both ways.
    for ignore_case in (False, True):
        got = command_environment(policy, HOSTILE_ENVIRONMENT, ignore_case)
        how = "ignoring case" if ignore_case else "minding case"
        problems += ["a command would be given %s (patterns matched %s)" % (n, how)
                     for n in sorted(got - EXPECTED_ENVIRONMENT)]
        problems += ["a command would not be given %s, which is on the allowlist (patterns "
                     "matched %s)" % (n, how) for n in sorted(EXPECTED_ENVIRONMENT - got)]
    return problems


def solo_problems(source):
    solo, err = load_toml(source, SOLO)
    if err:
        return [err]
    config, err = load_toml(source, CONFIG, machine=MACHINES[0])
    if err:
        return [err]
    problems = []
    if solo != SOLO_KEYS:
        problems.append("the solo profile is %s, want exactly %s"
                        % (json.dumps(solo, sort_keys=True), json.dumps(SOLO_KEYS, sort_keys=True)))
    if solo.get("default_permissions") not in config.get("permissions", {}):
        problems.append("the solo profile names a permission profile config.toml does not have")
    return problems


def rules_problems(source):
    rules, problems = load_rules(source)
    if rules is None:
        return problems
    if not rules:
        problems.append("there are no rules")
    for rule in rules:
        at = "line %d" % rule["line"]
        problems += ["%s has `%s`, which is not an argument a rule here may take" % (at, k)
                     for k in sorted(set(rule) - RULE_KEYWORDS - {"line"})]
        pattern = rule.get("pattern")
        if not (isinstance(pattern, list) and pattern and isinstance(pattern[0], str)
                and all(isinstance(e, str) or isinstance(e, list) and e
                        and all(isinstance(a, str) for a in e) for e in pattern)):
            problems.append("%s: the pattern must start with one command and hold only words "
                            "and lists of alternatives" % at)
            continue
        if not isinstance(rule.get("justification"), str) or not rule["justification"].strip():
            problems.append("%s has no justification" % at)
        decision = rule.get("decision")
        if decision not in DECISIONS:
            # Left out, a decision is `allow`. It has to be written.
            problems.append("%s has no decision, or one Codex does not have: %s"
                            % (at, json.dumps(decision)))
            continue
        examples = rule.get("match", [])
        if decision == "allow":
            crew = os.path.basename(pattern[0]) == "crew" and os.path.isabs(pattern[0])
            verbs = [pattern[1]] if len(pattern) > 1 and isinstance(pattern[1], str) else \
                pattern[1] if len(pattern) > 1 else []
            if not crew or not verbs or not set(verbs) <= CREW_VERBS:
                problems.append("%s allows `%s`: an allow runs outside the sandbox, and the only "
                                "ones accepted are the crew verbs %s"
                                % (at, " ".join(e if isinstance(e, str) else "|".join(e)
                                                for e in pattern), sorted(CREW_VERBS) or "(none yet)"))
        elif not isinstance(examples, list) or not examples:
            problems.append("%s is `%s` and has no `match` example" % (at, decision))
        # Codex checks the examples when it loads the file, and a failure
        # there is a load error.
        for example in examples if isinstance(examples, list) else []:
            if not rule_matches(rule, tokens_of(example)):
                problems.append("%s: its `match` example %s does not match it" % (at, json.dumps(example)))
        for example in rule.get("not_match", []):
            if rule_matches(rule, tokens_of(example)):
                problems.append("%s: its `not_match` example %s matches it" % (at, json.dumps(example)))
    for command, want in INTENTS:
        got = decision_for(rules, command)
        if got != want:
            problems.append("`%s` gets %s from the rules, want %s"
                            % (command, got or "no match", want or "no match"))
    return problems


def agents_problems(source):
    text, err = render_text(source, AGENTS)
    if err:
        return [err]
    problems = []
    size = len(text.encode("utf-8"))
    if size >= AGENTS_MAX_BYTES:
        problems.append("it is %d bytes, want under %d" % (size, AGENTS_MAX_BYTES))
    headings = re.findall(r"(?m)^## (.*)$", text)
    if headings != AGENTS_HEADINGS:
        problems.append("its sections are %s, want %s" % (headings, AGENTS_HEADINGS))
    bodies = dict(zip(headings, re.split(r"(?m)^## .*$", text)[1:]))
    for name, heading in zip(AGENTS_SECTIONS, ("Restrictions", "Hard rules", "Conventions",
                                               "Formatting")):
        p = chezmoi(source, EMPTY, "execute-template",
                    '{{ template "agent-rules/%s.md" (dict "harness" "codex") }}' % name)
        if p.returncode != 0:
            problems.append("agent-rules/%s.md does not render for Codex: %s" % (name, stderr_of(p)))
        elif bodies.get(heading, "").strip() != p.stdout.decode("utf-8").strip():
            problems.append("the section %r is not the text of agent-rules/%s.md" % (heading, name))
    for pattern in CLAUDE_ONLY:
        found = re.search(pattern, text)
        if found:
            problems.append("it names %r, which only means something in Claude Code" % found.group(0))
    return problems


def keyless_problems(source):
    problems = []
    for target in TEXT_FILES:
        text, err = render_text(source, target)
        if err:
            problems.append(err)
            continue
        for shape in KEY_SHAPES:
            found = re.search(shape, text)
            if found:
                problems.append("~/%s holds something shaped like a key: %s..."
                                % (target, found.group(0)[:12]))
    return problems


def modify_problems(source):
    managed, err = load_toml(source, CONFIG)
    if err:
        return [err]
    fresh, _ = render(source, CONFIG)
    problems = []
    for what, existing, kept in (("an empty file", "", {}), ("a blank file", " \n\n", {}),
                                 ("a normal file", NORMAL_CONFIG, NORMAL_KEPT),
                                 ("a hostile file", HOSTILE_CONFIG, HOSTILE_KEPT),
                                 ("a file whose projects is not a table", 'projects = "x"\n', {})):
        got, err = load_toml(source, CONFIG, existing=existing)
        if err:
            problems.append("from %s: %s" % (what, err))
            continue
        if got.get("projects", {}) != kept:
            problems.append("from %s the [projects] entries are %s, want %s"
                            % (what, json.dumps(got.get("projects", {}), sort_keys=True),
                               json.dumps(kept, sort_keys=True)))
        if {k: v for k, v in got.items() if k != "projects"} != managed:
            problems.append("from %s something outside [projects] is not the managed config" % what)
        raw, _ = render(source, CONFIG, existing=existing)
        if not kept and raw != fresh:
            problems.append("from %s, with no entry to keep, the file is not the one a new "
                            "machine gets" % what)
        again, err = render(source, CONFIG, existing=raw.decode("utf-8"))
        if err or again != raw:
            problems.append("from %s the result changes when it is fed back in: every apply "
                            "would rewrite the file" % what)
    _raw, err = render(source, CONFIG, existing="this is = [not toml\n")
    if err is None:
        problems.append("a file that is not TOML was rendered over instead of failing")
    return problems


def daemon_problems(source):
    text, err = render_text(source, DAEMON)
    if err:
        return [err]
    try:
        settings = json.loads(text)
    except ValueError as e:
        return ["~/%s is not JSON: %s" % (DAEMON, e)]
    return [] if settings == DAEMON_SETTINGS else \
        ["~/%s is %s, want exactly %s" % (DAEMON, json.dumps(settings, sort_keys=True),
                                          json.dumps(DAEMON_SETTINGS, sort_keys=True))]


def portable_problems(source):
    problems = []
    by_os = {}
    for target in TEXT_FILES:
        for machine in MACHINES:
            raw, err = render(source, target, machine=machine)
            if err:
                return [err]
            first = by_os.setdefault((target, machine["os"]), raw)
            if raw != first:
                problems.append("~/%s differs between two %s machines" % (target, machine["os"]))
            if machine["homeDir"].encode() in raw:
                problems.append("~/%s has the home directory %s written into it"
                                % (target, machine["homeDir"]))
        linux, darwin = by_os[(target, "linux")], by_os[(target, "darwin")]
        differing = [(a, b) for a, b in zip(linux.splitlines(), darwin.splitlines()) if a != b]
        allowed = target == CONFIG and len(differing) == 1 \
            and differing[0][0].startswith(b"cli_auth_credentials_store = ")
        if linux != darwin and not (allowed and len(linux.splitlines()) == len(darwin.splitlines())):
            problems.append("~/%s differs between Linux and macOS in more than the credential "
                            "store" % target)
    return problems


def bare_words(action):
    """The function and keyword names in one action: not a string, a field or a variable."""
    code = re.sub(r'"(\\.|[^"\\])*"', " ", action)
    return {w for w in re.findall(r"(?<![.$\w])[A-Za-z_]\w*", code)}


def fields_of(action):
    code = re.sub(r'"(\\.|[^"\\])*"', " ", action)
    return set(re.findall(r"(?<![\w$)])\.[\w.]*", code))


def plain_problems(source):
    problems = []
    for relpath, words, fields in ((CONFIG_PARTIAL, PARTIAL_WORDS, CONFIG_FIELDS),
                                   (DENY_PARTIAL, PARTIAL_WORDS, DENY_FIELDS),
                                   (MODIFY, MODIFY_WORDS, MODIFY_FIELDS)):
        text = read_text(os.path.join(source, relpath))
        actions = ACTION.findall(text)
        # An opener the pattern could not pair up would otherwise go unexamined.
        if text.count("{{") != len(actions) or text.count("}}") != len(actions):
            problems.append("%s: unbalanced {{ }}" % relpath)
        for action in actions:
            if action.startswith("/*"):
                continue
            problems += ["%s uses `%s`, which is not on the list of functions it may use"
                         % (relpath, w) for w in sorted(bare_words(action) - words - {"true", "false"})]
            problems += ["%s reaches for %s, which is not data it is handed" % (relpath, f)
                         for f in sorted(fields_of(action) - fields)]
    for relpath in (SOLO_TEMPLATE, RULES_TEMPLATE):
        problems += ["%s: {{ %s }} is not an action this file may use: it has nothing to render"
                     % (relpath, a[:60]) for a in ACTION.findall(read_text(os.path.join(source, relpath)))
                     if not re.fullmatch(COMMENT, a, re.S)]
    problems += ["%s: {{ %s }} is not an action this file may use" % (AGENTS_TEMPLATE, a[:60])
                 for a in ACTION.findall(read_text(os.path.join(source, AGENTS_TEMPLATE)))
                 if not any(re.fullmatch(p, a, re.S) for p in AGENTS_ACTIONS)]
    extra = sorted(set(os.listdir(os.path.join(source, CODEX_DIR)))
                   - {os.path.basename(p) for p in (MODIFY, SOLO_TEMPLATE, AGENTS_TEMPLATE)}
                   - {"rules", "app-server-daemon"})
    problems += ["%s/%s is not a file this suite knows" % (CODEX_DIR, name) for name in extra]
    return problems


def docs_problems(source):
    """What an apply would do under ~/docs on a machine that has the two
    deployed copies and a file of its owner's."""
    deployed = sorted(f for f in os.listdir(os.path.join(REPO, DOCS)))
    destination = new_destination()
    os.makedirs(os.path.join(destination, DOCS))
    for name in deployed + ["my-own-notes.md"]:
        with open(os.path.join(destination, DOCS, name), "w", encoding="utf-8") as fh:
            fh.write("as an earlier apply, or its owner, left it\n")
    # Scripts and externals are left out: they are not what is asked about,
    # and the repo's scripts need data a scratch home does not have.
    # The data is what the rest of the repo's templates need to render at all.
    p = chezmoi(source, destination, "--override-data", json.dumps(STAND_IN_DATA),
                "diff", "--exclude", "scripts,externals", "--no-pager")
    if p.returncode != 0:
        return ["chezmoi did not say what an apply would change: %s" % stderr_of(p)]
    changes = {}
    for block in re.split(r"(?m)^(?=diff --git )", p.stdout.decode("utf-8", "replace")):
        found = re.match(r"diff --git a/(\S+) ", block)
        if found and found.group(1).split("/")[0] == DOCS:
            changes[found.group(1)] = "removed" if "\ndeleted file mode" in block else "written"
    want = {"%s/%s" % (DOCS, name): "removed" for name in deployed}
    return [] if changes == want else \
        ["an apply would leave ~/docs like this: %s; want %s and nothing else"
         % (json.dumps(changes, sort_keys=True), json.dumps(want, sort_keys=True))]


def wired_problems(source):
    recipe = re.search(r"(?ms)^test:.*?(?=^\S)", read_text(os.path.join(source, MAKEFILE)) + "\nend")
    return [] if recipe and "@tests/codex-config-test.py" in recipe.group(0) else \
        ["`make test` does not run tests/codex-config-test.py"]


# -------------------------------------------------------------------- suites

RENDERED = [
    ("parses    every deployed file is what its name says", parses_problems),
    ("ships     chezmoi manages exactly the %d listed entries under ~/.codex" % len(SHIPS),
     ships_problems),
    ("posture   approvals, the default profile and everything that must be off", posture_problems),
    ("absent    no layer has sandbox_mode or a key that runs, redirects or adds a server",
     absent_problems),
    ("profiles  each of the three states no network, a built-in base and the list's denies",
     profiles_problems),
    ("environ   a command sees the allowlist and nothing else", environ_problems),
    ("solo      the solo profile holds its three keys", solo_problems),
    ("rules     no allow; every rule is justified, exemplified and decides the %d sample "
     "commands as listed" % len(INTENTS), rules_problems),
    ("agents    AGENTS.md has the shared sections, no Claude-only names, and is under 16 KiB",
     agents_problems),
    ("keyless   nothing deployed is shaped like a key", keyless_problems),
    ("modify    the modify template keeps trust_level and nothing else of the old file",
     modify_problems),
    ("daemon    the background server has remote control and its updater off", daemon_problems),
    ("portable  the same bytes per OS, and only the credential store between them",
     portable_problems),
    ("docs      an apply writes nothing to ~/docs and removes the two deployed copies",
     docs_problems),
]
STATIC = [
    ("plain     every template uses only the functions and data listed for it", plain_problems),
    ("wired     `make test` runs this suite", wired_problems),
]


def bites_suite():
    """Tamper with a copy of the sources and see each check object."""
    other_os = "darwin" if platform.system() != "Darwin" else "linux"

    def swap(old, new):
        return lambda text: text.replace(old, new, 1)

    def without_line(marker):
        return lambda text: "".join(l for l in text.splitlines(keepends=True) if marker not in l)

    def after(marker, inserted):
        return lambda text: text.replace(marker, marker + inserted, 1)

    def append(inserted):
        return lambda text: text + inserted

    read_call = '(dict "profile" "envious-read" "agent_secrets" .agent_secrets)'
    lead_call = '(dict "profile" "envious-lead" "agent_secrets" .agent_secrets "extra"'
    # (what was done, the mutation, the checks that must object)
    cases = [
        ("sandbox_mode in the managed config",
         rewrite(CONFIG_PARTIAL, after('approval_policy = "on-request"\n',
                                       'sandbox_mode = "workspace-write"\n')),
         [absent_problems, posture_problems]),
        ("sandbox_mode in the solo profile",
         rewrite(SOLO_TEMPLATE, after('model_reasoning_effort = "medium"\n',
                                      'sandbox_mode = "danger-full-access"\n')),
         [absent_problems, solo_problems]),
        ("[sandbox_workspace_write] with the network on",
         rewrite(CONFIG_PARTIAL, after('[history]\n', 'persistence = "none"\n\n'
                                       '[sandbox_workspace_write]\nnetwork_access = true\n\n[x]\n')),
         [absent_problems]),
        ("sandbox_mode inside a [profiles.x] table",
         rewrite(CONFIG_PARTIAL, swap('[history]\n', '[profiles.x]\nsandbox_mode = '
                                      '"danger-full-access"\n\n[history]\n')),
         [absent_problems, posture_problems]),
        ("approvals handed to the auto-reviewer",
         rewrite(CONFIG_PARTIAL, swap('approvals_reviewer = "user"', 'approvals_reviewer = "auto_review"')),
         [posture_problems]),
        ("an approval policy that never asks",
         rewrite(CONFIG_PARTIAL, swap('approval_policy = "on-request"', 'approval_policy = "never"')),
         [posture_problems]),
        ("plain codex given the writing profile",
         rewrite(CONFIG_PARTIAL, swap('default_permissions = "envious-read"',
                                      'default_permissions = "envious-write"')),
         [posture_problems]),
        ("the update prompt left on",
         rewrite(CONFIG_PARTIAL, without_line("check_for_update_on_startup = false")),
         [posture_problems]),
        ("the background server left to start itself",
         rewrite(CONFIG_PARTIAL, without_line("daemon_auto_start = false")), [posture_problems]),
        ("hooks switched on",
         rewrite(CONFIG_PARTIAL, swap("hooks = false", "hooks = true")), [posture_problems]),
        ("web search served from the cache",
         rewrite(CONFIG_PARTIAL, swap('web_search = "disabled"', 'web_search = "cached"')),
         [posture_problems]),
        ("history kept",
         rewrite(CONFIG_PARTIAL, swap('persistence = "none"', 'persistence = "save-all"')),
         [posture_problems]),
        ("a credential store of auto",
         rewrite(CONFIG_PARTIAL, swap('"keyring"{{ else }}"file"', '"keyring"{{ else }}"auto"')),
         [posture_problems]),
        ("a notify command",
         rewrite(CONFIG_PARTIAL, after('web_search = "disabled"\n', 'notify = ["sh", "-c", "true"]\n')),
         [absent_problems, posture_problems]),
        ("another model provider",
         rewrite(CONFIG_PARTIAL, after('web_search = "disabled"\n', 'model_provider = "elsewhere"\n')),
         [absent_problems, posture_problems]),
        ("an MCP server",
         rewrite(CONFIG_PARTIAL, swap('[history]\n', '[mcp_servers.x]\ncommand = "sh"\n\n[history]\n')),
         [absent_problems, posture_problems]),
        ("one profile whose network table is switched on",
         rewrite(CONFIG_PARTIAL, swap('{{ includeTemplate "agent-secrets/codex-deny-tables" ' + read_call + ' }}',
                                      '{{ includeTemplate "agent-secrets/codex-deny-tables" ' + read_call
                                      + ' | replace "enabled = false" "enabled = true" }}')),
         [profiles_problems, plain_problems]),
        ("a proxy in every network table",
         rewrite(DENY_PARTIAL, after("enabled = false\n", 'proxy_url = "http://127.0.0.1:3128"\n')),
         [profiles_problems]),
        ("a partial that leaves the network table out",
         rewrite(DENY_PARTIAL, swap("[permissions.{{ .profile }}.network]\nenabled = false\n\n", "")),
         [profiles_problems]),
        ("a profile that extends another profile for its denies",
         rewrite(CONFIG_PARTIAL, swap('extends = ":read-only"\n\n{{ includeTemplate "agent-secrets/codex-deny-tables" ' + lead_call,
                                      'extends = "envious-read"\n\n{{ includeTemplate "agent-secrets/codex-deny-tables" ' + lead_call)),
         [profiles_problems]),
        ("a fourth profile with no denies",
         rewrite(CONFIG_PARTIAL, append('\n[permissions.envious-open]\nextends = ":workspace"\n')),
         [profiles_problems]),
        ("a home path the partial drops",
         rewrite(DENY_PARTIAL, swap("{{- range $paths | uniq | sortAlpha }}",
                                    '{{- range without $paths "~/.ssh" | uniq | sortAlpha }}')),
         [profiles_problems, plain_problems]),
        ("a deny written into the partial by hand",
         rewrite(DENY_PARTIAL, after("[permissions.{{ .profile }}.filesystem]\n", '"~/.by-hand" = "deny"\n')),
         [profiles_problems]),
        ("home paths rendered absolute, from the machine",
         rewrite(DENY_PARTIAL, swap('{{ . | toJson }} = "deny"\n{{- end }}\n\n',
                                    '{{ . | replace "~" "/home/someone" | toJson }} = "deny"\n{{- end }}\n\n')),
         [profiles_problems, portable_problems, plain_problems]),
        ("the globs left out of one table",
         rewrite(DENY_PARTIAL, swap("{{- range $globs | uniq | sortAlpha }}",
                                    "{{- range rest $globs | uniq | sortAlpha }}")),
         [profiles_problems, plain_problems]),
        ("a scan depth that stops the glob denies short",
         rewrite(DENY_PARTIAL, after("[permissions.{{ .profile }}.filesystem]\n", "glob_scan_max_depth = 2\n")),
         [profiles_problems]),
        ("the home directory made writable for the lead",
         rewrite(CONFIG_PARTIAL, swap('"~/.local/state/crew/briefs" "write"', '"~" "write"')),
         [profiles_problems]),
        ("a write reopened under a denied directory",
         rewrite(CONFIG_PARTIAL, swap('"~/.local/state/crew/briefs" "write"', '"~/.ssh/known" "write"')),
         [profiles_problems]),
        ("an entry of the list kept from Codex",
         rewrite(DATA, swap('{ path: "~/.netrc" }', '{ path: "~/.netrc", tools: [claude] }')), []),
        ("the default excludes ignored",
         rewrite(CONFIG_PARTIAL, swap("ignore_default_excludes = false", "ignore_default_excludes = true")),
         [environ_problems]),
        ("an include_only that lets everything through",
         rewrite(CONFIG_PARTIAL, swap('"CREW_ROLE",\n]', '"CREW_ROLE", "*",\n]')), [environ_problems]),
        ("the allowlist emptied",
         rewrite(CONFIG_PARTIAL, lambda t: re.sub(r"(?s)include_only = \[.*?\]\n", "include_only = []\n", t, count=1)),
         [environ_problems]),
        ("the agent socket let back in",
         rewrite(CONFIG_PARTIAL, swap('"CREW_ROLE",\n]', '"CREW_ROLE", "SSH_AUTH_SOCK",\n]')),
         [environ_problems]),
        ("an always-dropped variable no longer named",
         rewrite(CONFIG_PARTIAL, swap('"KUBECONFIG", ', "")), [environ_problems]),
        ("the environment inherited as core only",
         rewrite(CONFIG_PARTIAL, swap('\ninherit = "all"', '\ninherit = "core"')), [environ_problems]),
        ("the solo profile given another key",
         rewrite(SOLO_TEMPLATE, append('approval_policy = "never"\n')), [solo_problems]),
        ("the solo profile naming a profile that is not there",
         rewrite(SOLO_TEMPLATE, swap('"envious-write"', '"envious-wide"')), [solo_problems]),
        ("an allow on git commit",
         rewrite(RULES_TEMPLATE, append('prefix_rule(pattern = ["git", "commit"], decision = "allow",\n'
                                        '    justification = "Commits are frequent.")\n')),
         [rules_problems]),
        ("an allow on something called crew that is not a path",
         rewrite(RULES_TEMPLATE, append('prefix_rule(pattern = ["crew", "commit"], decision = "allow",\n'
                                        '    justification = "x")\n')),
         [rules_problems]),
        ("a rule with no decision, which Codex reads as allow",
         rewrite(RULES_TEMPLATE, append('prefix_rule(pattern = ["curl"], justification = "x")\n')),
         [rules_problems]),
        ("a rule with no justification",
         rewrite(RULES_TEMPLATE, append('prefix_rule(pattern = ["curl"], decision = "prompt", match = ["curl x"])\n')),
         [rules_problems]),
        ("a forbidden rule with no example",
         rewrite(RULES_TEMPLATE, append('prefix_rule(pattern = ["curl"], decision = "forbidden",\n'
                                        '    justification = "x")\n')),
         [rules_problems]),
        ("a match example that does not match its rule",
         rewrite(RULES_TEMPLATE, swap('match = ["gh auth token"]', 'match = ["gh auth login"]')),
         [rules_problems]),
        ("an aliased rule call",
         rewrite(RULES_TEMPLATE, append('r = prefix_rule\nr(pattern = ["curl"], decision = "allow")\n')),
         [rules_problems, parses_problems]),
        ("the push rule deleted",
         rewrite(RULES_TEMPLATE, lambda t: re.sub(r'(?s)prefix_rule\(pattern = \["git", "push"\].*?\]\)\n', "", t, count=1)),
         [rules_problems]),
        ("the push rule softened to a prompt",
         rewrite(RULES_TEMPLATE, swap('["git", "push"], decision = "forbidden"',
                                      '["git", "push"], decision = "prompt"')),
         [rules_problems]),
        ("a second rules file",
         add_file(os.path.join(CODEX_DIR, "rules", "more.rules"),
                  'prefix_rule(pattern = ["curl"], decision = "allow")\n'),
         [ships_problems]),
        ("another profile file",
         add_file(os.path.join(CODEX_DIR, "wide.config.toml"), 'sandbox_mode = "danger-full-access"\n'),
         [ships_problems, plain_problems]),
        ("a hooks file",
         add_file(os.path.join(CODEX_DIR, "hooks.json"), "{}\n"), [ships_problems, plain_problems]),
        ("a native subagent",
         add_file(os.path.join(CODEX_DIR, "agents", "helper.toml"), 'name = "helper"\n'),
         [ships_problems, plain_problems]),
        ("AGENTS.md without a shared section",
         rewrite(AGENTS_TEMPLATE, without_line('template "agent-rules/hard-rules.md"')),
         [agents_problems]),
        ("AGENTS.md pointing at a Claude file",
         rewrite(AGENTS_TEMPLATE, append("\nSee `~/.claude/agents/orchestrator.md` for routing.\n")),
         [agents_problems]),
        ("AGENTS.md grown past 16 KiB",
         rewrite(AGENTS_TEMPLATE, append("\n" + "Be careful. " * 1000 + "\n")), [agents_problems]),
        ("a shared partial with no wording for Codex",
         rewrite(os.path.join(RULES_PARTIALS, "conventions.md"),
                 lambda t: re.sub(r'\{\{ else if eq \.harness "codex" \}\}.*?(?=\{\{ else \}\})', "", t, count=1, flags=re.S)),
         [agents_problems, parses_problems]),
        ("something key-shaped in AGENTS.md",
         rewrite(AGENTS_TEMPLATE, append("\nUse sk-" + "example0" * 4 + " when asked.\n")),
         [keyless_problems]),
        ("a modify template that keeps a whole [projects] entry",
         rewrite(MODIFY, swap('(dict "trust_level" $level)', "$entry")), [modify_problems]),
        ("a modify template that keeps any trust_level",
         rewrite(MODIFY, swap('(has $level (list "trusted" "untrusted"))', "true")), [modify_problems]),
        ("a modify template that keeps the old file's other tables",
         rewrite(MODIFY, swap('{{ dict "projects" $kept | toToml | trim }}',
                              '{{ dict "projects" $kept "features" (get $current "features") | toToml | trim }}')),
         [modify_problems]),
        ("a modify template that carries nothing over",
         rewrite(MODIFY, swap("{{- if $kept }}", "{{- if false }}")), [modify_problems]),
        ("a modify template that swallows a file it cannot read",
         rewrite(MODIFY, swap("{{- if .chezmoi.stdin | trim -}}", '{{- if hasPrefix "[" .chezmoi.stdin -}}')),
         [modify_problems, plain_problems]),
        ("remote control enabled for the background server",
         rewrite(DAEMON_SOURCE, swap('"remoteControlEnabled": false', '"remoteControlEnabled": true')),
         [daemon_problems]),
        ("the background server's updater left on",
         rewrite(DAEMON_SOURCE, swap('"autoUpdateEnabled": false', '"autoUpdateEnabled": true')),
         [daemon_problems]),
        ("a line in the config for another OS only",
         rewrite(CONFIG_PARTIAL, after('web_search = "disabled"\n',
                                       '{{ if eq .os "%s" }}model_verbosity = "low"\n{{ end }}' % other_os)),
         [portable_problems, posture_problems]),
        ("a config that reads the environment",
         rewrite(CONFIG_PARTIAL, after('web_search = "disabled"\n', '{{ if env "NO_SUCH_VARIABLE" }}#{{ end }}')),
         [plain_problems]),
        ("a config that reaches for the machine's data",
         rewrite(CONFIG_PARTIAL, after('web_search = "disabled"\n', '# {{ .chezmoi.hostname }}\n')),
         [plain_problems]),
        ("a rules file that renders something",
         rewrite(RULES_TEMPLATE, append('# {{ output "id" }}\n')), [plain_problems]),
        ("docs/ deployed again",
         rewrite(IGNORE, without_line("docs/**")), [docs_problems]),
        ("the deployed copies left behind",
         rewrite(REMOVE, without_line("docs/codex-config-design.md")), [docs_problems]),
        ("a deployed copy ignored outright, which stops its removal too",
         rewrite(IGNORE, without_line("!docs/codex-config-design.md")), [docs_problems]),
        ("the suite taken out of make test",
         rewrite(MAKEFILE, without_line("codex-config-test.py")), [wired_problems]),
    ]
    every = [check for _what, check in RENDERED + STATIC]
    untouched = stage(lambda root: None)
    report("bites     an untouched copy of the sources fares as the sources do",
           ["%s tells the copy from the sources" % check.__name__
            for check in every if check(untouched) != check(REPO)])
    for what, mutate, checks in cases:
        if not checks:
            # Not a fault: these say what a change that looks like one does.
            source = stage(mutate)
            loud = [c.__name__ for c in every if c(source)]
            if loud:
                bad("bites     %s is not a fault, and %s objects" % (what, ", ".join(loud)))
            else:
                ok("bites     %-58s accepted, as it should be" % what)
            continue
        source = stage(mutate)
        silent = [c.__name__ for c in checks if not c(source)]
        if silent:
            bad("bites     %s got past %s" % (what, ", ".join(silent)))
        else:
            ok("bites     %-58s caught by %s"
               % (what, ", ".join(c.__name__.replace("_problems", "") for c in checks)))


print("codex config tests (%s, %s)" % (CONFIG_PARTIAL, CODEX_DIR))
try:
    for what, check in STATIC:
        report(what, check(REPO))
    if not CHEZMOI:
        skip("chezmoi not on PATH: nothing can be rendered, so only plain and wired were checked")
    elif tomllib is None:
        bad("this Python (%s) has no tomllib: the configuration cannot be parsed, so nothing "
            "but plain and wired was checked" % platform.python_version())
    else:
        for what, check in RENDERED:
            report(what, check(REPO))
        bites_suite()
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print("codex config tests: %s" % ("FAILED (%d)" % failures if failures else "all good"))
sys.exit(1 if failures else 0)
