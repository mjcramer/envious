#!/usr/bin/env python3
"""Tests for the Claude Code mod that draws the agent list's rows.

  dot_claude/mods/agent-row/   deploys to ~/.claude/mods/agent-row/

The mod is TypeScript that only Claude Code can load, so its behaviour tests
live with it (tests/*.test.tsx in the mod) and are run by the `claude` binary
itself. This harness is the route from `make test` to them, and checks what
they cannot see from inside the mod: that the folder chezmoi deploys is one
Claude Code accepts, and that settings.json loads it.

The source folder is not a mod as it stands (chezmoi's `dot_claude-plugin`
is `.claude-plugin` only once deployed), so it is staged into a tempdir under
its deployed names first. Nothing under ~/.claude is read or written.

The contract, as properties:

  valid      `claude plugin validate` accepts the staged mod with no error and
             no warning
  contained  what the mod reaches is exactly: the AgentRow render hook,
             `$.agent.list`, and reading HOME. A new call on the engine (a
             process, the filesystem, the network) fails here until it is
             listed, so it cannot arrive unnoticed.
  behaves    `claude plugin test` passes: the row's layout, shed order, widths
             and colours, and what the hook hands the engine
  wired      settings.json names the deployed folder in CLAUDE_CODE_PLUGIN_DIRS
             under `env`, no longer sets `subagentStatusLine`, and the script
             that setting ran is gone from the source and listed for removal
             from machines that already have it

settings.json is a template in the source (dot_claude/settings.json.tmpl), so
"wired" reads it as chezmoi renders it. Without chezmoi on PATH that half of
"wired" is skipped with a notice.

Run:  tests/agent-row-test.py
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOD = os.path.join(REPO, "dot_claude", "mods", "agent-row")
SETTINGS = os.path.join(REPO, "dot_claude", "settings.json.tmpl")
REMOVE = os.path.join(REPO, ".chezmoiremove")
OLD_SCRIPT = os.path.join(REPO, "dot_claude", "executable_subagent-statusline.sh")

DEPLOYED = "~/.claude/mods/agent-row"

# Everything the hooks module may touch, as `claude plugin validate` reads it
# off the source. Widening this list is a decision, not a fix for a red test.
REACH = [
    "./register.ts hooks: ui.render{component=AgentRow}",
    "./register.ts calls: $.agent.list, $.env.get",
    "./register.ts env writes: nothing",
    "./register.ts env reads: HOME",
]

failures = 0


def ok(msg):
    print("  ok    %s" % msg)


def bad(msg):
    global failures
    failures += 1
    print("  FAIL  %s" % msg)


def deployed_name(name):
    """The one chezmoi attribute the mod's files use: `dot_` is a leading dot."""
    return "." + name[len("dot_"):] if name.startswith("dot_") else name


def stage(dest):
    """Copy the mod to `dest` under the names chezmoi deploys it with."""
    for root, dirs, files in os.walk(MOD):
        rel = os.path.relpath(root, MOD)
        parts = [] if rel == "." else [deployed_name(p) for p in rel.split(os.sep)]
        os.makedirs(os.path.join(dest, *parts), exist_ok=True)
        for name in files:
            shutil.copy(os.path.join(root, name),
                        os.path.join(dest, *parts, deployed_name(name)))


def claude(*args):
    return subprocess.run(["claude", "plugin"] + list(args), capture_output=True,
                          text=True, stdin=subprocess.DEVNULL)


def valid_suite(staged):
    p = claude("validate", "--json", staged)
    try:
        report = json.loads(p.stdout)
    except ValueError:
        bad("claude plugin validate --json: exit %d, no JSON report: %r"
            % (p.returncode, (p.stdout or p.stderr)[:200]))
        return

    parts = [report.get("manifest") or {}] + (report.get("contents") or [])
    errors = [e for part in parts for e in part.get("errors", [])]
    warnings = [w for part in parts for w in part.get("warnings", [])]
    if p.returncode == 0 and report.get("success") and not errors and not warnings:
        ok("claude plugin validate accepts the mod, no errors or warnings")
    else:
        bad("claude plugin validate: exit %d, errors %r, warnings %r"
            % (p.returncode, errors, warnings))

    modules = [m.get("path") for m in (report.get("provides") or {}).get("modules", [])]
    if modules == ["hooks/register.ts"]:
        ok("the mod provides one hooks module, hooks/register.ts")
    else:
        bad("the mod provides modules %r, want ['hooks/register.ts']" % (modules,))

    notes = [n for part in parts for n in part.get("notes", [])]
    if notes == REACH:
        ok("the mod reaches only the AgentRow hook, $.agent.list and HOME")
    else:
        bad("the mod's reach changed; validate reports:\n        %s\n      want:\n        %s"
            % ("\n        ".join(notes), "\n        ".join(REACH)))


def behaves_suite(staged):
    p = claude("test", staged)
    if p.returncode == 0:
        counts = [l.strip() for l in p.stdout.splitlines()
                  if l.strip().endswith((" pass", " fail"))]
        ok("claude plugin test: %s" % ", ".join(counts))
    else:
        failed = [l for l in p.stdout.splitlines() if not l.startswith("(pass)")]
        bad("claude plugin test: exit %d\n%s%s"
            % (p.returncode, "\n".join(failed), p.stderr))


def settings_suite():
    """The half of "wired" that reads ~/.claude/settings.json as chezmoi renders it."""
    if not shutil.which("chezmoi"):
        print("  skip  chezmoi not on PATH: settings.json not rendered, its "
              "wiring not checked")
        return
    with open(SETTINGS) as src:
        p = subprocess.run(["chezmoi", "execute-template", "--source", REPO],
                           stdin=src, check=False, capture_output=True, text=True)
    if p.returncode != 0:
        bad("chezmoi did not render settings.json: %s" % p.stderr.strip())
        return
    settings = json.loads(p.stdout)

    dirs = settings.get("env", {}).get("CLAUDE_CODE_PLUGIN_DIRS", "")
    if DEPLOYED in dirs.split(os.pathsep):
        ok("settings.json env.CLAUDE_CODE_PLUGIN_DIRS names %s" % DEPLOYED)
    else:
        bad("settings.json env.CLAUDE_CODE_PLUGIN_DIRS is %r, want %s in it"
            % (dirs, DEPLOYED))

    if "subagentStatusLine" in settings:
        bad("settings.json still sets subagentStatusLine: %r"
            % (settings["subagentStatusLine"],))
    else:
        ok("settings.json no longer sets subagentStatusLine")


def wired_suite():
    settings_suite()

    if os.path.exists(OLD_SCRIPT):
        bad("%s is still in the source" % os.path.relpath(OLD_SCRIPT, REPO))
    else:
        ok("the subagent status line script is gone from the source")

    with open(REMOVE) as fh:
        removed = [line.strip() for line in fh]
    if ".claude/subagent-statusline.sh" in removed:
        ok(".chezmoiremove retires the deployed ~/.claude/subagent-statusline.sh")
    else:
        bad(".chezmoiremove does not list .claude/subagent-statusline.sh, so the "
            "deployed copy would linger")

    with open(os.path.join(MOD, "hooks", "hooks.json")) as fh:
        named = json.load(fh).get("modules")
    if named == ["./register.ts"] and os.path.exists(os.path.join(MOD, "hooks", "register.ts")):
        ok("hooks/hooks.json names the module that is there")
    else:
        bad("hooks/hooks.json names %r" % (named,))

    if os.path.exists(os.path.join(MOD, "dot_claude-plugin", "plugin.json")):
        ok("the manifest is under dot_claude-plugin, so it deploys as .claude-plugin")
    else:
        bad("no manifest at dot_claude-plugin/plugin.json: a `.claude-plugin` "
            "source folder is not one chezmoi deploys")


print("agent-row mod tests (%s)" % os.path.relpath(MOD, REPO))
TMP = tempfile.mkdtemp(prefix="agent-row-test-")
try:
    wired_suite()
    if not shutil.which("claude"):
        print("  skip  claude not on PATH: the mod was not validated and its "
              "own tests were not run")
    else:
        staged = os.path.join(TMP, "agent-row")
        stage(staged)
        valid_suite(staged)
        behaves_suite(staged)
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print("agent-row mod tests: %s"
      % ("FAILED (%d)" % failures if failures else "all good"))
sys.exit(1 if failures else 0)
