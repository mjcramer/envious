#!/usr/bin/env python3
"""Tests for the shared list of secret paths and each tool's denies derived from it.

  .chezmoidata/agent-secrets.yaml                     the list: paths and patterns only
  .chezmoitemplates/agent-secrets/claude-read-denies  Claude's spelling of it
  dot_claude/settings.json.tmpl                       deploys to ~/.claude/settings.json
  tests/golden/claude/settings-deny-floor.json        permissions.deny, in full

One list names what no agent may read; each tool's config spells that its own
way. What keeps the two from drifting is this suite: it reads the list as
chezmoi does, derives each tool's strings from it on its own (not through the
template), and holds the rendered config to them in both directions.

Rendering goes through `chezmoi cat` on the target path with --source at this
checkout and --destination and HOME at throwaway directories, as in
agent-rules-test.py: nothing under the real home is read or written.

The contract, as properties:

  shaped     every entry is a home path or a workspace glob written in a small
             alphabet, with no key the derivation does not know. A `claude:`
             value is a Read(...) rule and nothing else: the list can add read
             denies to Claude, never another kind of rule. Nothing in the data
             can be a secret's value, a URL or a host
  valid      the rendered ~/.claude/settings.json is JSON, and its deny list
             is sorted and without repeats, as it always was. No deny opens
             with `!` or `./!`: in the gitignore syntax these rules use, that
             negates the pattern, and a negated deny is a carve-out
  refuses    a list that leaves Claude with no Read(...) deny fails the
             render instead of producing a settings.json that does not parse
  derived    every entry for Claude is in permissions.deny in Claude's
             spelling, with each rule its `claude:` lists
  only       every Read(...) deny there comes from the list: one added to the
             template by hand fails here, and so does an entry kept to Codex
             that reaches Claude anyway
  rooted     every Read(**/<name>) deny has Read(//**/<name>) beside it.
             Claude reads a **/ rule from the session's directory down, and an
             agent's session starts in a worktree beside the main checkout, so
             the **/ rule alone leaves the checkout's own .env readable from
             there. //**/ is the name anywhere on the machine
  floor     permissions.deny is exactly settings-deny-floor.json: every
             Bash, Edit and Read deny that ships, one per line. A deny cannot
             go missing unnoticed, whether it was typed into the template or
             came from the list, and a new one is not shipped until its line
             is there too. So a change to what agents are denied is always a
             changed line in that file, in the commit that makes it, where a
             reviewer sees it. Regenerate it with the command below and read
             the diff
  sole       agent_secrets is defined in agent-secrets.yaml and nowhere else
             in the source: chezmoi merges every file under .chezmoidata, at
             any depth, a .chezmoidata.<format> file beside it and the data of
             the config template over it, and a list replaces a list whole, so
             a second definition would quietly swap the denies
  guards     the Edit deny on crew's records under .git/crew is there
  keeps      no Read deny covers ~/.claude/projects: Claude's agents re-read
             their transcripts there after a context compaction
  portable   the same bytes with .chezmoi.os, .chezmoi.arch, the home
             directory, the user and the host overridden to other machines'
             values
  plain      settings.json.tmpl has one template call and a comment, and the
             partial uses only the functions listed below, none of which can
             read the machine
  wired      the agent-team self-test re-runs when the list, the partial or
             the settings template changes, or when the list as this machine's
             data differs, and it checks the deployed deny list against the
             floor: a machine's own chezmoi config can replace the list where
             this suite, which renders from the source alone, cannot see it
  deployed   that check in the self-test does what "wired" takes on trust:
             lifted out of the script and run on made-up settings, it passes
             the floor, and the floor with more on top, and fails a list that
             is one entry short and a permissions.deny that is not a list
  codex     the same two directions for Codex's permission profiles: every
             entry for Codex is a "deny" in each profile, home paths in its
             filesystem table and globs under ":workspace_roots", and no
             other deny is there. Each profile states them itself: one that
             extends another profile of the file is a fault, because Codex
             0.172.0 lets a profile extend a built-in base only. Skipped, by
             name, if private_dot_codex/ is absent; the check itself is always
             exercised on a config made up here in the shape that ships.
             tests/codex-config-test.py holds the rest of that config
  bites      each check above fails on a source tree tampered with in the way
             it exists to catch

Without chezmoi on PATH only "plain", "wired", "deployed" and "sole" run; the
rest is skipped with a notice, since the list is read through chezmoi (the
tests are stdlib-only and Python has no YAML parser of its own).

The floor is regenerated, after a deliberate change to the denies, with

  chezmoi execute-template --source . < dot_claude/settings.json.tmpl \\
      | python3 -c 'import json, sys; \\
          print(json.dumps(json.load(sys.stdin)["permissions"]["deny"], indent=2))' \\
      > tests/golden/claude/settings-deny-floor.json

Run:  tests/agent-secrets-test.py
"""

import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(".chezmoidata", "agent-secrets.yaml")
PARTIAL = os.path.join(".chezmoitemplates", "agent-secrets", "claude-read-denies")
TEMPLATE = os.path.join("dot_claude", "settings.json.tmpl")
TARGET = os.path.join(".claude", "settings.json")
FLOOR = os.path.join(REPO, "tests", "golden", "claude", "settings-deny-floor.json")
SELFTEST = os.path.join(".chezmoiscripts", "run_onchange_after_claude-agent-team-selftest.sh.tmpl")
DATA_DIR = ".chezmoidata"
CONFIG_TEMPLATE = re.compile(r"\.chezmoi\.[a-z]+\.tmpl")      # .chezmoi.toml.tmpl, or .yaml, .json, ...
CODEX_DIR = "private_dot_codex"
CODEX_PARTIAL = "codex/config.toml"

TOOLS = ("claude", "codex")
ENTRY_KEYS = {"path", "glob", "dir", "tools", "claude"}

# What a value in the list may look like. Narrow on purpose: none of these can
# hold a URL, a host, a key or a token, and a `claude:` value can only ever be
# a read deny. Widening one is a decision, not a fix for a red test.
HOME_PATH = re.compile(r"~(/[A-Za-z0-9._-][A-Za-z0-9 ._-]*)+")
WORKSPACE_GLOB = re.compile(r"\*\*(/[A-Za-z0-9._*-]+)+")
CLAUDE_RULE = re.compile(r"Read\((~|\.|\*\*|//\*\*)(/[A-Za-z0-9._*-][A-Za-z0-9 ._*-]*)+\)")

# Must be in permissions.deny whatever the list says. Claude-side agents are
# not sandboxed; this keeps the Edit tool off crew's gate and run records.
# Both spellings are needed: Claude reads a **/ rule from the session's
# directory down, and an agent's session starts in its own worktree, beside
# the main checkout whose .git holds the records. //**/ is anywhere on the
# machine.
GUARDS = ["Edit(**/.git/crew/**)", "Edit(//**/.git/crew/**)"]

# Claude is told to read these; a Read deny that covers them breaks it.
KEPT_FOR_CLAUDE = "~/.claude/projects"

# Every template action settings.json.tmpl may contain, trim markers and outer
# spaces removed.
TEMPLATE_ACTIONS = [
    r'/\*.*\*/',
    r'template "agent-secrets/claude-read-denies" \.agent_secrets',
]
# Every bare word the partial's actions may use. All of them compute on the
# data they are handed; none reads the OS, the environment, PATH, a file or a
# command's output, so the partial renders the same everywhere.
PARTIAL_WORDS = {"range", "if", "else", "end", "ne", "not", "len", "pick", "fail", "printf", "toJson",
                 "has", "get", "default", "list", "hasKey", "append", "concat", "uniq", "sortAlpha"}

# Machines the rendered file must not differ between.
ELSEWHERE = [{"os": o, "arch": a, "homeDir": h, "username": "someone", "hostname": "elsewhere"}
             for o, h in (("linux", "/home/someone"), ("darwin", "/Users/someone"),
                          ("windows", "C:/Users/someone"))
             for a in ("amd64", "arm64")]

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

TMP = tempfile.mkdtemp(prefix="agent-secrets-test-")
SCRATCH_HOME = os.path.join(TMP, "home")
DESTINATION = os.path.join(TMP, "destination")
os.makedirs(SCRATCH_HOME)
os.makedirs(DESTINATION)

CHEZMOI = shutil.which("chezmoi")
# HOME decides where chezmoi looks for its config, state and cache unless an
# XDG variable says otherwise; both go, so only --source feeds a render.
CHEZMOI_ENV = {k: v for k, v in os.environ.items() if not k.startswith("XDG_")}
CHEZMOI_ENV["HOME"] = SCRATCH_HOME


def chezmoi(source, *args, stdin=None):
    return subprocess.run([CHEZMOI, "--source", source, "--destination", DESTINATION, *args],
                          check=False, capture_output=True, env=CHEZMOI_ENV,
                          input=stdin, stdin=None if stdin is not None else subprocess.DEVNULL)


def read_text(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def stderr_of(p):
    return p.stderr.decode("utf-8", "replace").strip()[:300]


def stage(mutate):
    """A copy of the list, the partial, the template and the self-test, changed by `mutate(root)`.

    The self-test is there to be read, not rendered: what it includes is not copied.
    """
    root = tempfile.mkdtemp(prefix="source-", dir=TMP)
    for rel in (DATA, PARTIAL, TEMPLATE, SELFTEST):
        os.makedirs(os.path.dirname(os.path.join(root, rel)), exist_ok=True)
        shutil.copy(os.path.join(REPO, rel), os.path.join(root, rel))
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


# ------------------------------------------------------------------- loading
# Each returns (value, None) or (None, why not).

def load_entries(source):
    """The list as chezmoi hands it to a template: {"home": [...], "workspace": [...]}."""
    p = chezmoi(source, "execute-template", "{{ .agent_secrets | toJson }}")
    if p.returncode != 0:
        return None, "chezmoi did not read %s: %s" % (DATA, stderr_of(p))
    data = json.loads(p.stdout)
    if not isinstance(data, dict) or set(data) != {"home", "workspace"} \
            or not all(isinstance(v, list) for v in data.values()):
        return None, "%s: agent_secrets must hold exactly the lists `home` and `workspace`" % DATA
    return data, None


def render(source, machine=None):
    """The bytes of ~/.claude/settings.json as chezmoi would write it."""
    args = ["cat", os.path.join(DESTINATION, TARGET)]
    if machine is not None:
        args = ["--override-data", json.dumps({"chezmoi": machine})] + args
    p = chezmoi(source, *args)
    if p.returncode != 0:
        return None, "chezmoi did not render it: %s" % stderr_of(p)
    return p.stdout, None


def load_deny(source):
    """permissions.deny of the rendered settings, in file order."""
    raw, err = render(source)
    if err:
        return None, err
    try:
        deny = json.loads(raw)["permissions"]["deny"]
    except (ValueError, KeyError, TypeError) as e:
        return None, "the rendered settings.json has no readable permissions.deny: %s" % e
    if not isinstance(deny, list) or not all(isinstance(d, str) for d in deny):
        return None, "permissions.deny is not a list of strings"
    return deny, None


# ---------------------------------------------------------------- derivation
# The test's own reading of the table in the list's header. It is written
# apart from the template on purpose: the two have to agree.

def for_tool(entry, tool):
    return tool in entry.get("tools", TOOLS)


def expected_claude(entries):
    """Every Read(...) rule the list gives Claude."""
    rules = set()
    for entry in entries["home"] + entries["workspace"]:
        if not for_tool(entry, "claude"):
            continue
        if "glob" in entry:
            rules.add("Read(%s)" % entry["glob"])
        elif entry.get("dir"):
            rules.add("Read(%s/**)" % entry["path"])
        else:
            rules.add("Read(%s)" % entry["path"])
        rules.update(entry.get("claude", []))
    return rules


def expected_codex(entries):
    """(home paths, workspace globs) that are "deny" in every Codex profile."""
    return ({e["path"] for e in entries["home"] if for_tool(e, "codex")},
            {e["glob"] for e in entries["workspace"] if for_tool(e, "codex")})


# -------------------------------------------------------------------- checks
# Each returns a list of problems, empty when the tree at `source` is sound, so
# that "bites" can turn the same checks on a tampered copy.

def entry_problems(entry, group):
    """What is wrong with one entry of `home` or `workspace`."""
    if not isinstance(entry, dict):
        return ["is not a mapping"]
    problems = ["has a key the derivation does not know: %s" % k
                for k in sorted(set(entry) - ENTRY_KEYS)]
    kind, shape = ("path", HOME_PATH) if group == "home" else ("glob", WORKSPACE_GLOB)
    other = "glob" if kind == "path" else "path"
    value = entry.get(kind)
    if other in entry or not isinstance(value, str):
        problems.append("must have a `%s` and no `%s`, as every entry under `%s`" % (kind, other, group))
    elif not shape.fullmatch(value) or ".." in value.split("/"):
        problems.append("`%s` is not %s" % (kind, "a plain path under ~/" if kind == "path"
                                             else "a **/ pattern"))
    if "dir" in entry and (entry["dir"] is not True or kind != "path"):
        problems.append("`dir` is only ever `true`, and only on a path")
    tools = entry.get("tools", list(TOOLS))
    if not isinstance(tools, list) or not tools or len(set(tools)) != len(tools) \
            or not set(tools) <= set(TOOLS):
        problems.append("`tools` must name one or both of %s" % ", ".join(TOOLS))
        tools = []
    rules = entry.get("claude", [])
    if not isinstance(rules, list) or not rules and "claude" in entry:
        problems.append("`claude` must be a list of Read(...) rules")
        rules = []
    for rule in rules:
        if not isinstance(rule, str) or not CLAUDE_RULE.fullmatch(rule) or ".." in rule.split("/"):
            problems.append("`claude` holds %r, which is not a Read(...) rule on a path" % (rule,))
    if rules and "claude" not in tools:
        problems.append("lists `claude` rules but is not for Claude")
    return problems


def shaped_problems(source):
    entries, err = load_entries(source)
    if err:
        return [err]
    problems = []
    for group in ("home", "workspace"):
        seen = set()
        for entry in entries[group]:
            name = entry.get("path", entry.get("glob")) if isinstance(entry, dict) else None
            where = "%s entry %s" % (group, json.dumps(name if name is not None else entry))
            problems += ["%s %s" % (where, p) for p in entry_problems(entry, group)]
            if name in seen:
                problems.append("%s is listed twice" % where)
            seen.add(name)
        if not entries[group]:
            problems.append("`%s` is empty" % group)
    return problems


def valid_problems(source):
    deny, err = load_deny(source)
    if err:
        return [err]
    problems = []
    if deny != sorted(deny):
        problems.append("permissions.deny is not sorted")
    if len(deny) != len(set(deny)):
        problems.append("permissions.deny repeats %s" % sorted({d for d in deny if deny.count(d) > 1}))
    problems += ["%s negates its pattern: a deny must not carve anything out" % d
                 for d in deny if "(!" in d or "(./!" in d]
    raw, _ = render(source)
    if not raw.endswith(b"}\n") or b"\r" in raw:
        problems.append("the rendered file does not end in one newline, or has a carriage return")
    return problems


def claude_sets(source):
    """(Read denies the list gives Claude, Read denies in the rendered settings)."""
    entries, err = load_entries(source)
    if err:
        return None, None, err
    deny, err = load_deny(source)
    if err:
        return None, None, err
    return expected_claude(entries), {d for d in deny if d.startswith("Read(")}, None


def derived_problems(source):
    want, got, err = claude_sets(source)
    if err:
        return [err]
    return ["%s is on the list for Claude and not in permissions.deny" % r for r in sorted(want - got)]


def only_problems(source):
    want, got, err = claude_sets(source)
    if err:
        return [err]
    return ["%s is in permissions.deny and does not come from %s" % (r, DATA)
            for r in sorted(got - want)]


def rooted_problems(source):
    deny, err = load_deny(source)
    if err:
        return [err]
    return ["%s stops at the session's directory and Read(//%s is not beside it" % (d, d[len("Read("):])
            for d in deny if d.startswith("Read(**/") and "Read(//" + d[len("Read("):] not in deny]


def refuses_problems(source):
    """The partial on lists that give Claude nothing: it must fail, and say why."""
    problems = []
    for what, data in (("an empty list", '(dict "home" list "workspace" list)'),
                       ("a list kept to Codex",
                        '(dict "home" (list (dict "path" "~/.x" "tools" (list "codex"))) "workspace" list)')):
        p = chezmoi(source, "execute-template", '[{{ template "agent-secrets/claude-read-denies" %s }}]' % data)
        if p.returncode == 0:
            problems.append("the partial rendered %r for %s" % (p.stdout.decode("utf-8", "replace"), what))
        elif b"no Read(...) deny" not in p.stderr:
            problems.append("the partial failed for %s without saying why: %s" % (what, stderr_of(p)))
    return problems


def floor_problems(source):
    deny, err = load_deny(source)
    if err:
        return [err]
    with open(FLOOR, encoding="utf-8") as fh:
        floor = json.load(fh)
    return ["%s was denied and no longer is" % d for d in floor if d not in deny] \
        + ["%s is denied and has no line in %s: add it in the same commit"
           % (d, os.path.relpath(FLOOR, REPO)) for d in deny if d not in floor]


def sole_problems(source):
    """Other places in the source that define agent_secrets. Static: no render.

    chezmoi takes data from every file under .chezmoidata/ at any depth, from a
    .chezmoidata.<format> file beside that directory, and from the config
    template in whichever format it is written (seen with chezmoi 2.74.1).
    """
    others = {os.path.relpath(os.path.join(folder, f), source)
              for folder, _, files in os.walk(os.path.join(source, DATA_DIR)) for f in files}
    others |= {f for f in os.listdir(source)
               if f.startswith(DATA_DIR + ".") or CONFIG_TEMPLATE.fullmatch(f)}
    return ["%s mentions agent_secrets; %s is the only place the list may be defined" % (f, DATA)
            for f in sorted(others - {DATA})
            if os.path.isfile(os.path.join(source, f)) and "agent_secrets" in read_text(os.path.join(source, f))]


def guards_problems(source):
    deny, err = load_deny(source)
    if err:
        return [err]
    return ["%s is not in permissions.deny" % g for g in GUARDS if g not in deny]


def keeps_problems(source):
    deny, err = load_deny(source)
    if err:
        return [err]
    parts = KEPT_FOR_CLAUDE.split("/")
    above = ["/".join(parts[:n]) for n in range(1, len(parts) + 1)]      # ~, ~/.claude, ...
    covering = {"Read(%s)" % a for a in above} | {"Read(%s/**)" % a for a in above} \
        | {"Read(%s/*)" % a for a in above[1:]}
    return ["%s would keep Claude from %s" % (d, KEPT_FOR_CLAUDE) for d in deny if d in covering]


def portable_problems(source):
    here, err = render(source)
    if err:
        return [err]
    problems = []
    for machine in ELSEWHERE:
        got, err = render(source, machine)
        where = "%s/%s" % (machine["os"], machine["arch"])
        if err:
            problems.append("as %s, %s" % (where, err))
        elif got != here:
            problems.append("as %s it is %d bytes and here %d" % (where, len(got), len(here)))
    return problems


def bare_words(action):
    """The function and keyword names in one action: not a string, a field or a variable."""
    code = re.sub(r'"(\\.|[^"\\])*"', " ", action)
    return {w for w in re.findall(r"(?<![.$\w])[A-Za-z_]\w*", code)}


def plain_problems(source):
    problems = []
    template = read_text(os.path.join(source, TEMPLATE))
    actions = ACTION.findall(template)
    problems += ["%s: {{ %s }} is not an action this file may use" % (TEMPLATE, a[:80])
                 for a in actions if not any(re.fullmatch(p, a, re.S) for p in TEMPLATE_ACTIONS)]
    calls = [a for a in actions if a.startswith("template ")]
    if len(calls) != 1:
        problems.append("%s places the Read(...) denies %d times, want once" % (TEMPLATE, len(calls)))
    partial = read_text(os.path.join(source, PARTIAL))
    for where, text in ((TEMPLATE, template), (PARTIAL, partial)):
        # An opener the pattern could not pair up would otherwise go unexamined.
        found = len(ACTION.findall(text))
        if text.count("{{") != found or text.count("}}") != found:
            problems.append("%s: unbalanced {{ }}" % where)
    for action in ACTION.findall(partial):
        if action.startswith("/*"):
            continue
        if ".chezmoi" in action:
            problems.append("%s reaches for .chezmoi in {{ %s }}" % (PARTIAL, action[:80]))
        for word in sorted(bare_words(action) - PARTIAL_WORDS):
            problems.append("%s uses `%s`, which is not on the list of functions it may use"
                            % (PARTIAL, word))
    return problems


def wired_problems(source):
    hashed = re.findall(r'\{\{ include "([^"]+)" \| sha256sum \}\}', read_text(os.path.join(source, SELFTEST)))
    text = read_text(os.path.join(source, SELFTEST))
    problems = ["%s is not hashed in %s, so a change to it would not re-run the self-test" % (w, SELFTEST)
                for w in (TEMPLATE, PARTIAL, DATA) if w not in hashed]
    if "{{ .agent_secrets | toJson | sha256sum }}" not in text:
        problems.append("%s does not hash .agent_secrets as rendered, so a machine's own override "
                        "of the list would not re-run it" % SELFTEST)
    if '{{ include "%s" -}}' % os.path.relpath(FLOOR, REPO) not in text:
        problems.append("%s does not include the floor to check the deployed deny list against" % SELFTEST)
    return problems


def deployed_problems(source):
    """The self-test's deny check, run on made-up deployed settings. Static: no render.

    The check is the Python the script feeds "$DENY_FLOOR" to. It is run here as
    the script runs it, on a settings file and the floor, without the rest of
    the self-test, which needs a deployed ~/.claude.
    """
    check = re.search(r'"\$DENY_FLOOR" <<\'PY\'\n(.*?)\nPY\n', read_text(os.path.join(source, SELFTEST)), re.S)
    if not check:
        return ['%s has no check fed "$DENY_FLOOR" to lift out and run' % SELFTEST]
    with open(FLOOR, encoding="utf-8") as fh:
        floor = json.load(fh)
    rooted = next(d for d in floor if d.startswith("Read(//**/"))
    problems = []
    for what, deny, sound in (
            ("the floor", floor, True),
            ("the floor and a deny of the machine's own", floor + ["Read(~/.x)"], True),
            ("a list without %s" % rooted, [d for d in floor if d != rooted], False),
            ("an empty list", [], False),
            ("one string holding every rule", " ".join(floor), False),
            ("an object keyed by the rules", dict.fromkeys(floor, True), False)):
        settings = os.path.join(TMP, "deployed-settings.json")
        with open(settings, "w", encoding="utf-8") as fh:
            json.dump({"permissions": {"deny": deny}}, fh)
        p = subprocess.run([sys.executable, "-", settings, json.dumps(floor)], check=False,
                           capture_output=True, input=check.group(1).encode("utf-8"))
        if (p.returncode == 0) != sound:
            problems.append("the self-test %s %s as the deployed permissions.deny"
                            % ("fails" if sound else "passes", what))
    return problems


# --------------------------------------------------------------------- codex

def codex_denies(profiles, name):
    """(home denies, workspace denies, problems) one permission profile states.

    Only its own tables count. A built-in base (":read-only", ":workspace")
    brings no deny, and those are the only bases Codex 0.172.0 lets a profile
    extend (codex-rs/core/src/config/permissions.rs), so a profile that leans
    on another profile of the file for its denies has none.
    """
    profile = profiles.get(name)
    if not isinstance(profile, dict):
        return set(), set(), ["permissions.%s is not a table" % name]
    home, workspace, problems = set(), set(), []
    base = profile.get("extends", "")
    if not isinstance(base, str) or (base and not base.startswith(":")):
        problems.append("permissions.%s extends %s, which is not a built-in base: its denies "
                        "have to be its own" % (name, json.dumps(base)))
    filesystem = profile.get("filesystem", {})
    for key, value in filesystem.items():
        if value == "deny":
            home.add(key)
        elif key == ":workspace_roots" and isinstance(value, dict):
            workspace |= {k for k, v in value.items() if v == "deny"}
            problems += ["%s: \":workspace_roots\".%s is a table" % (name, json.dumps(k))
                         for k, v in value.items() if isinstance(v, dict)]
        elif isinstance(value, dict) and "deny" in json.dumps(value):
            problems.append("%s: a deny is nested under %s, where this test does not look"
                            % (name, json.dumps(key)))
    return home, workspace, problems


def codex_problems(config, entries):
    """Both directions for a parsed Codex config: the list's denies, and no others."""
    profiles = config.get("permissions")
    if not isinstance(profiles, dict) or not profiles:
        return ["the Codex config has no [permissions.<name>] profile"]
    want_home, want_workspace = expected_codex(entries)
    problems = []
    for name in sorted(profiles):
        home, workspace, found = codex_denies(profiles, name)
        problems += found
        for missing, extra, table in ((want_home - home, home - want_home, "filesystem"),
                                      (want_workspace - workspace, workspace - want_workspace,
                                       'filesystem.":workspace_roots"')):
            problems += ["%s is on the list for Codex and not a deny in permissions.%s.%s"
                         % (json.dumps(m), name, table) for m in sorted(missing)]
            problems += ["permissions.%s.%s denies %s, which does not come from %s"
                         % (name, table, json.dumps(x), DATA) for x in sorted(extra)]
    return problems


def drafted_codex_config(entries):
    """A config in the shape that ships, made from the list.

    Three profiles, each on a built-in base and each stating the denies.
    """
    home, workspace = expected_codex(entries)

    def filesystem():
        tables = {path: "deny" for path in home}
        tables[":workspace_roots"] = {glob: "deny" for glob in workspace}
        return tables
    return {"permissions": {
        "envious-read": {"extends": ":read-only", "filesystem": filesystem()},
        "envious-lead": {"extends": ":read-only",
                         "filesystem": dict(filesystem(), **{"~/.local/state/crew/briefs": "write"})},
        "envious-write": {"extends": ":workspace",
                          "filesystem": dict(filesystem(), **{"~/.claude": "read"})},
    }}


def codex_suite():
    entries, err = load_entries(REPO)
    if err:
        bad("codex     %s" % err)
        return
    # The check on a made-up config: sound as drafted, and it objects to each
    # way a profile can part from the list.
    sound = drafted_codex_config(entries)
    report("codex     the check accepts a config in the shape that ships", codex_problems(sound, entries))
    home, workspace = (sorted(s) for s in expected_codex(entries))
    cases = []
    for what, change in (
            ("a home path one profile does not deny",
             lambda c: c["permissions"]["envious-write"]["filesystem"].pop(home[0])),
            ("a glob one profile does not deny",
             lambda c: c["permissions"]["envious-read"]["filesystem"][":workspace_roots"].pop(workspace[0])),
            ("a deny that is not on the list",
             lambda c: c["permissions"]["envious-read"]["filesystem"].update({"~/.not-listed": "deny"})),
            ("a profile that extends another one instead of stating the denies",
             lambda c: c["permissions"]["envious-lead"].update(
                 {"extends": "envious-read", "filesystem": {"~/.local/state/crew/briefs": "write"}})),
            ("a profile that extends another one and states the denies too",
             lambda c: c["permissions"]["envious-lead"].update({"extends": "envious-read"}))):
        config = drafted_codex_config(entries)
        change(config)
        if not codex_problems(config, entries):
            cases.append("%s got past the check" % what)
    report("codex     the check objects to a missing deny, an unlisted one and a profile "
           "that extends another", cases)

    if not os.path.isdir(os.path.join(REPO, CODEX_DIR)):
        skip("codex     %s/ is absent: no Codex config to hold to the list yet" % CODEX_DIR)
        return
    try:
        import tomllib
    except ImportError:
        bad("codex     %s/ is here but this Python (%s) has no tomllib to read its config with"
            % (CODEX_DIR, platform.python_version()))
        return
    # The partial is handed the three things it reads and nothing else, as
    # private_dot_codex/modify_private_config.toml hands them. The deny tables
    # do not depend on the first two.
    p = chezmoi(REPO, "execute-template",
                '{{ template "%s" (dict "os" .chezmoi.os "keyring" false '
                '"agent_secrets" .agent_secrets) }}' % CODEX_PARTIAL)
    if p.returncode != 0:
        bad("codex     chezmoi did not render the partial %s: %s" % (CODEX_PARTIAL, stderr_of(p)))
        return
    try:
        config = tomllib.loads(p.stdout.decode("utf-8"))
    except (ValueError, UnicodeDecodeError) as e:
        bad("codex     the rendered %s is not TOML: %s" % (CODEX_PARTIAL, e))
        return
    report("codex     every profile denies what the list gives Codex, and nothing else",
           codex_problems(config, entries))


# -------------------------------------------------------------------- suites

def static_suite():
    report("plain     the settings template and the partial use only what is listed", plain_problems(REPO))
    report("wired     the self-test hashes the list, the partial and the template, and holds the floor",
           wired_problems(REPO))
    report("deployed  the self-test's deny check passes the floor and fails less than it, or a non-list",
           deployed_problems(REPO))
    report("sole      agent_secrets is defined in %s and nowhere else" % DATA, sole_problems(REPO))
    if os.path.exists(os.path.join(REPO, "dot_claude", "settings.json")):
        bad("dot_claude/settings.json is back beside the template: two sources for one target")
    else:
        ok("plain     dot_claude/settings.json.tmpl is the only source of ~/.claude/settings.json")


def render_suite():
    entries, err = load_entries(REPO)
    deny, deny_err = load_deny(REPO)
    counts = "" if err or deny_err else " (%d entries; %d of %d denies are Read rules)" % (
        len(entries["home"]) + len(entries["workspace"]),
        sum(d.startswith("Read(") for d in deny), len(deny))
    report("shaped    the list holds paths and patterns in the known shape%s" % counts,
           shaped_problems(REPO))
    report("valid     the rendered settings.json is JSON with a sorted deny list", valid_problems(REPO))
    report("derived   every entry for Claude is denied in Claude's spelling", derived_problems(REPO))
    report("only      every Read(...) deny comes from the list", only_problems(REPO))
    report("rooted    every Read(**/...) deny has its //**/ spelling beside it", rooted_problems(REPO))
    report("refuses   a list with nothing for Claude fails the render", refuses_problems(REPO))
    with open(FLOOR, encoding="utf-8") as fh:
        floor = json.load(fh)
    report("floor     permissions.deny is the floor, all %d lines of it" % len(floor), floor_problems(REPO))
    report("guards    %s is denied" % ", ".join(GUARDS), guards_problems(REPO))
    report("keeps     no Read deny covers %s" % KEPT_FOR_CLAUDE, keeps_problems(REPO))

    # The overrides are only worth something if this chezmoi honours them.
    probe = chezmoi(REPO, "--override-data", '{"chezmoi": {"os": "probe-os"}}',
                    "execute-template", "{{ .chezmoi.os }}")
    if probe.returncode != 0 or probe.stdout != b"probe-os":
        skip("this chezmoi cannot override .chezmoi.os: other machines not rendered")
    else:
        report("portable  the same bytes as here when rendered as %s"
               % ", ".join("%s/%s" % (m["os"], m["arch"]) for m in ELSEWHERE), portable_problems(REPO))


def bites_suite():
    """Tamper with a copy of the sources and see each check object."""
    other_os = "darwin" if platform.system() != "Darwin" else "linux"

    def without_line(marker):
        def change(text):
            lines = text.splitlines(keepends=True)
            return "".join(l for l in lines if marker not in l)
        return change

    def with_entry(entry):
        return lambda text: text.replace("  home:\n", "  home:\n    - %s\n" % entry, 1)

    def before_denies(inserted):
        return lambda text: text.replace("{{ template ", inserted + "{{ template ", 1)

    def second_data_file(relpath):
        # It keeps the rules the list had before this suite existed and drops
        # the rest.
        def mutate(root):
            os.makedirs(os.path.dirname(os.path.join(root, relpath)), exist_ok=True)
            with open(os.path.join(root, relpath), "w", encoding="utf-8") as fh:
                fh.write('agent_secrets:\n  home:\n'
                         '    - { path: "~/.ssh", dir: true, claude: ["Read(**/.ssh/**)"] }\n'
                         '    - { path: "~/.aws/credentials" }\n'
                         '    - { path: "~/.kube/config" }\n')
        return mutate

    # (what was done, the mutation, the checks that must object)
    cases = [
        ("an entry taken off the list",
         rewrite(DATA, without_line('path: "~/.gnupg"')), [floor_problems]),
        ("an entry kept to Codex",
         rewrite(DATA, lambda t: t.replace('{ path: "~/.npmrc" }',
                                           '{ path: "~/.npmrc", tools: [codex] }', 1)),
         [floor_problems]),
        ("an entry added without its line in the floor",
         rewrite(DATA, with_entry('{ path: "~/.x" }')), [floor_problems]),
        # Sorts after agent-secrets.yaml, so chezmoi lets it win.
        ("a second data file redefining the home paths",
         second_data_file(os.path.join(DATA_DIR, "zz-local.yaml")), [floor_problems, sole_problems]),
        ("a second data file in a subdirectory",
         second_data_file(os.path.join(DATA_DIR, "zz", "local.yaml")), [floor_problems, sole_problems]),
        ("a second data file beside the data directory",
         second_data_file(DATA_DIR + ".yaml"), [sole_problems]),
        ("a config template that defines the list, in YAML",
         second_data_file(".chezmoi.yaml.tmpl"), [sole_problems]),
        ("an entry with claude: rules kept to Codex",
         rewrite(DATA, lambda t: t.replace('{ path: "~/.ssh", dir: true,',
                                           '{ path: "~/.ssh", dir: true, tools: [codex],', 1)),
         [floor_problems, shaped_problems]),
        ("a glob's //**/ spelling removed",
         rewrite(DATA, lambda t: t.replace(', "Read(//**/.env)"', "", 1)),
         [floor_problems, rooted_problems]),
        ("a glob's only claude: rule, the //**/ one, removed",
         rewrite(DATA, lambda t: t.replace(', claude: ["Read(//**/*.key)"]', "", 1)),
         [floor_problems, rooted_problems]),
        ("a //**/ spelling narrowed to the home directory",
         rewrite(DATA, lambda t: t.replace('"Read(//**/id_rsa*)"', '"Read(~/**/id_rsa*)"', 1)),
         [floor_problems, rooted_problems]),
        ("the //**/ spelling of the .ssh rule removed",
         rewrite(DATA, lambda t: t.replace(', "Read(//**/.ssh/**)"', "", 1)),
         [floor_problems, rooted_problems]),
        ("a new glob with no //**/ spelling",
         rewrite(DATA, lambda t: t.replace("  workspace:\n", '  workspace:\n    - { glob: "**/.x" }\n', 1)),
         [floor_problems, rooted_problems]),
        ("a Read deny added to the template by hand",
         rewrite(TEMPLATE, before_denies('      "Read(~/.by-hand)",\n')), [only_problems]),
        # NotebookEdit sorts between the Edit and the Read rules, where this
        # lands, so it is the negation and not the order that is objected to.
        ("a negated deny in the template",
         rewrite(TEMPLATE, before_denies('      "NotebookEdit(!~/.x)",\n')), [valid_problems]),
        ("a deny negated behind ./ in the template",
         rewrite(TEMPLATE, before_denies('      "NotebookEdit(./!.x)",\n')), [valid_problems]),        ("a partial that renders nothing for an empty list",
         rewrite(PARTIAL, lambda t: t.replace("{{- if not $denies -}}", "{{- if false -}}", 1)),
         [refuses_problems]),
        ("a deny from the floor deleted from the template",
         rewrite(TEMPLATE, without_line('"Bash(git push)"')), [floor_problems]),
        ("the crew records deny for the session's tree deleted",
         rewrite(TEMPLATE, without_line(GUARDS[0])), [guards_problems]),
        ("the crew records deny for anywhere deleted",
         rewrite(TEMPLATE, without_line(GUARDS[1])), [guards_problems]),
        ("a partial that drops the /** of a directory",
         rewrite(PARTIAL, lambda t: t.replace('"Read(%s/**)"', '"Read(%s)"', 1)),
         [derived_problems, only_problems]),
        ("a partial that skips the claude: rules",
         rewrite(PARTIAL, lambda t: t.replace("concat $denies .claude", "$denies", 1)),
         [derived_problems, floor_problems]),
        ("a claude: value that is a Bash rule",
         rewrite(DATA, with_entry('{ path: "~/.x", claude: ["Bash(rm *)"] }')), [shaped_problems]),
        ("a claude: value that is an Edit rule",
         rewrite(DATA, with_entry('{ path: "~/.x", claude: ["Edit(~/.x)"] }')), [shaped_problems]),
        ("a claude: value with a second rule folded in",
         rewrite(DATA, with_entry('{ path: "~/.x", claude: ["Read(~/.x)\\", \\"Bash(rm *)"] }')),
         [shaped_problems]),
        ("a URL where a path belongs",
         rewrite(DATA, with_entry('{ path: "https://vault.example/v1/secret" }')), [shaped_problems]),
        ("a value beside a path",
         rewrite(DATA, with_entry('{ path: "~/.x", value: "hunter2" }')), [shaped_problems]),
        ("a path that climbs out of the home directory",
         rewrite(DATA, with_entry('{ path: "~/../other/.ssh", dir: true }')), [shaped_problems]),
        ("a glob among the home paths",
         rewrite(DATA, with_entry('{ glob: "**/.x" }')), [shaped_problems]),
        ("an entry listed twice",
         rewrite(DATA, with_entry('{ path: "~/.netrc" }')), [shaped_problems]),
        ("a rule that covers Claude's transcripts",
         rewrite(DATA, with_entry('{ path: "~/.claude", dir: true }')), [keeps_problems]),
        ("the transcripts entry opened to Claude",
         rewrite(DATA, lambda t: t.replace(", tools: [codex] }", " }", 1)), [keeps_problems]),
        ("a line in the template for another OS only",
         rewrite(TEMPLATE, before_denies('{{ if eq .chezmoi.os "%s" }}      "Edit(~/.x)",\n{{ end }}'
                                         % other_os)),
         [portable_problems, plain_problems]),
        ("a partial reading the environment",
         rewrite(PARTIAL, lambda t: t + '{{- if env "NO_SUCH_VARIABLE" }},{{ end -}}\n'),
         [plain_problems]),
        ("a partial reading PATH",
         rewrite(PARTIAL, lambda t: t + '{{- if lookPath "no-such-tool" }},{{ end -}}\n'),
         [plain_problems]),
        ("a self-test that takes a deny of any type",
         rewrite(SELFTEST, lambda t: t.replace("if not isinstance(deny, list):", "if False:", 1)),
         [deployed_problems]),
        ("a self-test that never finds a deny missing",
         rewrite(SELFTEST, lambda t: t.replace("if d not in deny]", "if d not in deny and False]", 1)),
         [deployed_problems]),
    ]
    every = [shaped_problems, valid_problems, derived_problems, only_problems, rooted_problems,
             floor_problems, guards_problems, keeps_problems, portable_problems, plain_problems,
             sole_problems, refuses_problems, deployed_problems]
    untouched = stage(lambda root: None)
    report("bites     an untouched copy of the sources fares as the sources do",
           ["%s tells the copy from the sources" % check.__name__
            for check in every if check(untouched) != check(REPO)])
    for what, mutate, checks in cases:
        source = stage(mutate)
        silent = [c.__name__ for c in checks if not c(source)]
        if silent:
            bad("bites     %s got past %s" % (what, ", ".join(silent)))
        else:
            ok("bites     %-52s caught by %s"
               % (what, ", ".join(c.__name__.replace("_problems", "") for c in checks)))


print("agent secrets tests (%s, %s)" % (DATA, TEMPLATE))
try:
    static_suite()
    if CHEZMOI:
        render_suite()
        codex_suite()
        bites_suite()
    else:
        skip("chezmoi not on PATH: the list cannot be read, so shaped, valid, derived, only, "
             "rooted, refuses, floor, guards, keeps, portable, codex and bites were not checked")
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print("agent secrets tests: %s" % ("FAILED (%d)" % failures if failures else "all good"))
sys.exit(1 if failures else 0)
