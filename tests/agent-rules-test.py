#!/usr/bin/env python3
"""Golden test for the working rules that are shared between agent harnesses.

  .chezmoitemplates/agent-rules/*.md    the shared section bodies (partials)
  dot_claude/CLAUDE.md.tmpl             deploys to ~/.claude/CLAUDE.md
  tests/golden/claude/CLAUDE.md.golden  what ~/.claude/CLAUDE.md must be, byte for byte

The rules are written once and rendered into each harness's instruction file.
What keeps that safe is that the rendered file is a known quantity: this suite
renders it the way `chezmoi apply` would and compares it with the committed
golden copy. A rule is changed by editing the partial (or the template) and
regenerating the golden in the same commit, so the diff under review shows the
deployed text and not only the template:

  chezmoi execute-template --source . < dot_claude/CLAUDE.md.tmpl \\
      > tests/golden/claude/CLAUDE.md.golden

The golden is not named CLAUDE.md, so that Claude Code never loads it as a
second copy of the instructions when it works under tests/.

Rendering goes through `chezmoi cat` on the target path, which resolves the
source name (`.tmpl`, `dot_`) and the partials exactly as an apply does, with
--source at this checkout and --destination and HOME at throwaway directories:
nothing under the real home is read or written, and no machine's chezmoi
config can colour the result.

The contract, as properties:

  golden     the rendered ~/.claude/CLAUDE.md equals the golden copy byte for
             byte
  portable   the same holds with .chezmoi.os, .chezmoi.arch, the home
             directory, the user and the host overridden to other machines'
             values: the rules are the same everywhere
  plain      the partials and the template use only the template actions
             listed below. That is what makes "portable" hold for things an
             override cannot simulate (the environment, PATH, a command's
             output), and it keeps .chezmoi out of a partial's reach: a
             partial is handed the harness name and nothing else
  shaped     each partial is a section body: no heading, no blank line at
             either end, exactly one final newline
  refuses    a partial that words a sentence per harness fails for a harness
             it has no wording for, instead of handing it another's
  wired      the agent-team self-test re-runs when the template or any partial
             changes, every file it hashes exists, and it renders
  bites      each check above fails on a source tree tampered with in the way
             it exists to catch

Without chezmoi on PATH the checks that render are skipped with a notice, as
in title-test.py; "plain", "shaped" and the static half of "wired" still run.

Run:  tests/agent-rules-test.py
"""

import difflib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTIALS_DIR = os.path.join(".chezmoitemplates", "agent-rules")
TEMPLATE = os.path.join("dot_claude", "CLAUDE.md.tmpl")
TARGET = os.path.join(".claude", "CLAUDE.md")
GOLDEN = os.path.join(REPO, "tests", "golden", "claude", "CLAUDE.md.golden")
SELFTEST = os.path.join(".chezmoiscripts", "run_onchange_after_claude-agent-team-selftest.sh.tmpl")

# The sections CLAUDE.md takes from the partials, in the order it has them.
PARTIALS = ("restrictions", "hard-rules", "conventions", "formatting")
HARNESS = "claude"

# Every template action a partial may contain, trim markers and outer spaces
# removed. Nothing here can read the machine, so a partial renders the same
# everywhere. Widening this list is a decision, not a fix for a red test.
PARTIAL_ACTIONS = [
    r'/\*.*\*/',
    r'(else )?if (eq|ne) \.harness "[a-z-]+"',
    r'else',
    r'end',
    r'fail \(printf "[^"{}]*" \.harness\)',
]
# The same for CLAUDE.md.tmpl: it names its harness and places the partials.
TEMPLATE_ACTIONS = [
    r'/\*.*\*/',
    r'\$rules := dict "harness" "%s"' % HARNESS,
    r'template "agent-rules/[a-z-]+\.md" \$rules',
]

# Machines the rendered file must not differ between. The host's own values
# are covered by "golden"; these stand in for everyone else's.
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

TMP = tempfile.mkdtemp(prefix="agent-rules-test-")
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


def read(path):
    with open(path, "rb") as fh:
        return fh.read()


def read_text(path):
    return read(path).decode("utf-8")


def partial_path(source, name):
    return os.path.join(source, PARTIALS_DIR, name + ".md")


def partial_names(source):
    """Every partial in the tree, the ones CLAUDE.md does not use included."""
    return sorted(f[:-3] for f in os.listdir(os.path.join(source, PARTIALS_DIR)) if f.endswith(".md"))


def stage(mutate):
    """A copy of the rule sources, changed by `mutate(root)`: a tampered tree for "bites"."""
    root = tempfile.mkdtemp(prefix="source-", dir=TMP)
    shutil.copytree(os.path.join(REPO, ".chezmoitemplates"), os.path.join(root, ".chezmoitemplates"))
    os.makedirs(os.path.join(root, os.path.dirname(TEMPLATE)))
    shutil.copy(os.path.join(REPO, TEMPLATE), os.path.join(root, TEMPLATE))
    mutate(root)
    return root


def rewrite(relpath, change):
    """A mutation for stage(): `change(text)` replaces one file's contents.

    The changes used below hang on the files' structure (the start, a heading,
    the end), never on a rule's wording, so editing a rule cannot break them.
    """
    def mutate(root):
        path = os.path.join(root, relpath)
        text = read_text(path)
        changed = change(text)
        if changed == text:
            raise AssertionError("the mutation left %s as it was" % relpath)
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(changed)
    return mutate


# -------------------------------------------------------------------- checks
# Each returns a list of problems, empty when the tree at `source` is sound, so
# that "bites" can turn the same checks on a tampered copy.

def common_prefix(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))


def first_difference(got, want):
    n = common_prefix(got, want)
    lines = difflib.unified_diff(want.decode("utf-8", "replace").splitlines(),
                                 got.decode("utf-8", "replace").splitlines(),
                                 "golden", "rendered", lineterm="", n=0)
    shown = [line[:160] for line in lines][2:8]
    return "differs from the golden at byte %d (%d bytes rendered, %d golden)\n          %s" % (
        n, len(got), len(want), "\n          ".join(shown) or "(the difference is in line endings)")


def render(source, machine=None):
    """(bytes of ~/.claude/CLAUDE.md as chezmoi would write it, None) or (None, why not)."""
    args = ["cat", os.path.join(DESTINATION, TARGET)]
    if machine is not None:
        args = ["--override-data", json.dumps({"chezmoi": machine})] + args
    p = chezmoi(source, *args)
    if p.returncode != 0:
        return None, "chezmoi did not render it: %s" % p.stderr.decode("utf-8", "replace").strip()[:300]
    return p.stdout, None


def golden_problems(source):
    got, err = render(source)
    if err:
        return [err]
    want = read(GOLDEN)
    return [] if got == want else [first_difference(got, want)]


def portable_problems(source):
    """Other machines against this one's render, not against the golden: a
    reworded rule is one "golden" failure, not one per machine as well."""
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
            problems.append("as %s it is %d bytes and here %d; they part at byte %d"
                            % (where, len(got), len(here), common_prefix(got, here)))
    return problems


def action_problems(text, allowed, where):
    actions = ACTION.findall(text)
    problems = ["%s: {{ %s }} is not an action this file may use" % (where, a[:80])
                for a in actions if not any(re.fullmatch(p, a, re.S) for p in allowed)]
    # An opener the pattern could not pair up would otherwise go unexamined.
    if text.count("{{") != len(actions) or text.count("}}") != len(actions):
        problems.append("%s: unbalanced {{ }}" % where)
    return problems


def plain_problems(source):
    problems = []
    for name in partial_names(source):
        problems += action_problems(read_text(partial_path(source, name)), PARTIAL_ACTIONS,
                                    "agent-rules/%s.md" % name)
    template = read_text(os.path.join(source, TEMPLATE))
    problems += action_problems(template, TEMPLATE_ACTIONS, TEMPLATE)
    called = re.findall(r'template "agent-rules/([a-z-]+)\.md"', template)
    if tuple(called) != PARTIALS:
        problems.append("%s calls the partials %s, want %s" % (TEMPLATE, called, list(PARTIALS)))
    return problems


def shaped_problems(source):
    problems = []
    for name in PARTIALS:
        if not os.path.exists(partial_path(source, name)):
            problems.append("agent-rules/%s.md is missing" % name)
    for name in partial_names(source):
        text, where = read_text(partial_path(source, name)), "agent-rules/%s.md" % name
        if not text.endswith("\n") or text.endswith("\n\n") or text.startswith("\n"):
            problems.append("%s must start with text and end with exactly one newline" % where)
        if "\r" in text:
            problems.append("%s has a carriage return" % where)
        if re.search(r"^#", text, re.M):
            problems.append("%s has a heading; headings belong to each harness's file" % where)
    return problems


def refuses_problems(source):
    problems = []
    for name in partial_names(source):
        if ".harness" not in read_text(partial_path(source, name)):
            continue
        call = '{{ template "agent-rules/%s.md" (dict "harness" "no-such-harness") }}' % name
        p = chezmoi(source, "execute-template", call)
        if p.returncode == 0:
            problems.append("agent-rules/%s.md rendered for a harness it has no wording for" % name)
        elif b"no-such-harness" not in p.stderr:
            problems.append("agent-rules/%s.md failed without naming the harness: %s"
                            % (name, p.stderr.decode("utf-8", "replace").strip()[:200]))
    return problems


# -------------------------------------------------------------------- suites

def static_suite():
    report("plain     partials and template use only the listed template actions", plain_problems(REPO))
    report("shaped    every partial is a section body ending in one newline", shaped_problems(REPO))
    if os.path.exists(os.path.join(REPO, "dot_claude", "CLAUDE.md")):
        bad("dot_claude/CLAUDE.md is back beside the template: two sources for one target")
    else:
        ok("shaped    dot_claude/CLAUDE.md.tmpl is the only source of ~/.claude/CLAUDE.md")


def render_suite():
    report("golden    rendered ~/.claude/CLAUDE.md is the golden copy, byte for byte (%d bytes)"
           % len(read(GOLDEN)), golden_problems(REPO))

    # The overrides are only worth something if this chezmoi honours them.
    probe = chezmoi(REPO, "--override-data", '{"chezmoi": {"os": "probe-os"}}',
                    "execute-template", "{{ .chezmoi.os }}")
    if probe.returncode != 0 or probe.stdout != b"probe-os":
        skip("this chezmoi cannot override .chezmoi.os: other machines not rendered")
    else:
        report("portable  the same bytes as here when rendered as %s"
               % ", ".join("%s/%s" % (m["os"], m["arch"]) for m in ELSEWHERE), portable_problems(REPO))

    report("refuses   a harness without wording of its own is an error, in every partial that has any",
           refuses_problems(REPO))


def wired_suite(rendering):
    text = read_text(os.path.join(REPO, SELFTEST))
    hashed = re.findall(r'\{\{ include "([^"]+)" \| sha256sum \}\}', text)
    wanted = [TEMPLATE] + [os.path.join(PARTIALS_DIR, n + ".md") for n in partial_names(REPO)]
    report("wired     the self-test hashes the template and every partial",
           ["%s is not hashed in %s" % (w, SELFTEST) for w in wanted if w not in hashed])
    report("wired     every file the self-test hashes exists",
           ["%s is hashed but missing" % h for h in hashed if not os.path.exists(os.path.join(REPO, h))])
    if not rendering:
        return
    p = chezmoi(REPO, "execute-template", stdin=text.encode("utf-8"))
    if p.returncode == 0 and b"{{" not in p.stdout:
        ok("wired     the self-test script renders")
    else:
        bad("the self-test script does not render: %s" % p.stderr.decode("utf-8", "replace").strip()[:300])


def bites_suite(rendering):
    """Tamper with a copy of the sources and see each check object."""
    other_os = "darwin" if platform.system() != "Darwin" else "linux"
    formatting = os.path.join(PARTIALS_DIR, "formatting.md")
    restrictions = os.path.join(PARTIALS_DIR, "restrictions.md")

    def before(inserted):
        return lambda text: inserted + text

    def after_first_heading(inserted):
        return lambda text: re.sub(r"(?m)^(## .*)$", lambda m: m.group(1) + inserted, text, count=1)

    # (what was done, the mutation, the checks that must object, needs chezmoi)
    cases = [
        ("a reworded rule",
         rewrite(formatting, before("Above all: ")), [golden_problems], True),
        ("a blank line at the end of a partial",
         rewrite(formatting, lambda text: text + "\n"), [golden_problems, shaped_problems], True),
        ("a space at the end of a template line",
         rewrite(TEMPLATE, after_first_heading(" ")), [golden_problems], True),
        ("a line in the template for another OS only",
         rewrite(TEMPLATE, after_first_heading('\n{{ if eq .chezmoi.os "%s" }}brew{{ end }}' % other_os)),
         [portable_problems, plain_problems], True),
        ("a partial reaching for .chezmoi.os",
         rewrite(restrictions, before('{{ if eq .chezmoi.os "%s" }}brew{{ end }}' % other_os)),
         [golden_problems, plain_problems], True),
        # These render the same on any machine an override can describe; only
        # the action list sees them.
        ("a partial reading PATH",
         rewrite(restrictions, before('{{ if lookPath "no-such-tool" }}brew{{ end }}')),
         [plain_problems], False),
        ("a partial reading the environment",
         rewrite(restrictions, before('{{ env "NO_SUCH_VARIABLE" }}')), [plain_problems], False),
        ("a heading inside a partial",
         rewrite(formatting, before("## Style\n")), [shaped_problems], False),
    ]
    # Taking the refusal out of a partial that has one hands every harness the
    # first harness's sentence. No partial has to have one.
    refusal = re.compile(r"\{\{ else \}\}\{\{ fail [^}]*\}\}")
    guarded = [n for n in partial_names(REPO) if refusal.search(read_text(partial_path(REPO, n)))]
    if guarded:
        cases.append(("a harness given another's wording",
                      rewrite(os.path.join(PARTIALS_DIR, guarded[0] + ".md"),
                              lambda text: refusal.sub("", text)),
                      [refuses_problems], True))
    # The control: an untouched copy fares as the sources themselves do, so
    # what objects below objects to the mutation and not to the copying.
    every = [plain_problems, shaped_problems]
    if rendering:
        every += [golden_problems, portable_problems, refuses_problems]
    untouched = stage(lambda root: None)
    report("bites     an untouched copy of the sources fares as the sources do",
           ["%s tells the copy from the sources" % check.__name__
            for check in every if check(untouched) != check(REPO)])

    for what, mutate, checks, needs_chezmoi in cases:
        if needs_chezmoi and not rendering:
            continue
        source = stage(mutate)
        silent = [c.__name__ for c in checks if not c(source)]
        if silent:
            bad("bites     %s got past %s" % (what, ", ".join(silent)))
        else:
            ok("bites     %-44s caught by %s"
               % (what, ", ".join(c.__name__.replace("_problems", "") for c in checks)))


print("agent rules tests (%s, %s)" % (TEMPLATE, PARTIALS_DIR))
try:
    static_suite()
    if CHEZMOI:
        render_suite()
    else:
        skip("chezmoi not on PATH: golden, portable and refuses not checked")
    wired_suite(rendering=bool(CHEZMOI))
    bites_suite(rendering=bool(CHEZMOI))
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print("agent rules tests: %s" % ("FAILED (%d)" % failures if failures else "all good"))
sys.exit(1 if failures else 0)
