#!/usr/bin/env python3
"""Behaviour tests for the `remote-unlock` fish function.

  private_dot_config/fish/functions/remote-unlock.fish
  private_dot_config/fish/completions/remote-unlock.fish

Nothing here reaches a real machine or a real session. fish runs with PATH set
to one scratch directory that holds a stub `ssh` and a stub `loginctl` and
nothing else, so the real ones cannot be found even if a stub is missing. The
stub ssh records its arguments and then runs its last one, the remote script,
with `sh -c` (and again with `bash -c`, the remote login shell), which is what
the far side would do; the stub loginctl answers from FAKE_* variables and
records each call.

The contract, as properties:

  unlocks    with a signed-in user on seat0, the session that is unlocked is
             seat0's active one, status is 0 and the reminder about the
             physical screen is printed
  refuses    no active session, or one whose Class is not `user` (the login
             screen is `greeter`): nothing is unlocked, status 3, and stderr
             says nobody is signed in
  passes on  ssh's own failure status is returned and no success is claimed;
             so is a failing loginctl
  remote     the script reaches ssh as one argument with its $(...) intact,
             after the destination, which follows `--`
  arguments  none, two, an empty one or one starting with `-` print usage on
             stderr, return 2 and never run ssh; -h and --help print help on
             stdout and return 0
  parses     both files pass `fish --no-execute`

Skipped with a notice when fish is not installed.

Run:  tests/remote-unlock-test.py
"""

import os
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FISH_DIR = os.path.join(REPO, "private_dot_config", "fish")
FUNCTION = os.path.join(FISH_DIR, "functions", "remote-unlock.fish")
COMPLETION = os.path.join(FISH_DIR, "completions", "remote-unlock.fish")
DEST = "user@host"

failures = 0


def ok(msg):
    print("  ok    %s" % msg)


def bad(msg):
    global failures
    failures += 1
    print("  FAIL  %s" % msg)


def check(cond, msg, detail=""):
    if cond:
        ok(msg)
    else:
        bad("%s%s" % (msg, ": %s" % detail if detail else ""))


# ------------------------------------------------------------------ fixtures

FISH = shutil.which("fish")
SH = shutil.which("sh")
BASH = shutil.which("bash")

TMP = tempfile.mkdtemp(prefix="remote-unlock-test-")
BIN = os.path.join(TMP, "bin")
HOME = os.path.join(TMP, "home")
SSH_LOG = os.path.join(TMP, "ssh.log")
LOGINCTL_LOG = os.path.join(TMP, "loginctl.log")
os.makedirs(BIN)
os.makedirs(HOME)

# One argument per line, a line of dashes between arguments, so a multi-line
# argument (the script) can be told from several.
SSH_STUB = """#!%(sh)s
for arg in "$@"; do printf '%%s\\n----\\n' "$arg" >>"$SSH_LOG"; done
[ -n "$FAKE_SSH_STATUS" ] && exit "$FAKE_SSH_STATUS"
for last in "$@"; do :; done
exec "$FAKE_REMOTE_SHELL" -c "$last"
"""

LOGINCTL_STUB = """#!%(sh)s
echo "$*" >>"$LOGINCTL_LOG"
case "$1" in
    show-seat)      echo "$FAKE_ACTIVE"; exit "${FAKE_SEAT_STATUS:-0}" ;;
    show-session)   echo "$FAKE_CLASS" ;;
    unlock-session) exit 0 ;;
    *)              exit 64 ;;
esac
"""


def stub(name, text):
    path = os.path.join(BIN, name)
    with open(path, "w") as fh:
        fh.write(text % {"sh": SH})
    os.chmod(path, 0o755)


def run(*args, shell=None, **fake):
    """`remote-unlock ARGS` in a fish that can find only the stubs."""
    for log in (SSH_LOG, LOGINCTL_LOG):
        if os.path.exists(log):
            os.remove(log)
    env = {"PATH": BIN, "HOME": HOME, "SSH_LOG": SSH_LOG, "LOGINCTL_LOG": LOGINCTL_LOG,
           "FAKE_REMOTE_SHELL": shell or SH}
    env.update({"FAKE_" + k.upper(): v for k, v in fake.items()})
    # The function is sourced, not autoloaded, and its arguments are passed as
    # fish's own $argv so no quoting is done here.
    return subprocess.run(
        [FISH, "--no-config", "-c", 'source $argv[1]; remote-unlock $argv[2..]', FUNCTION, *args],
        check=False, capture_output=True, text=True, env=env, cwd=TMP, stdin=subprocess.DEVNULL)


def log(path):
    if not os.path.exists(path):
        return ""
    with open(path) as fh:
        return fh.read()


def ssh_args():
    return log(SSH_LOG).split("\n----\n")[:-1]


def unlocked():
    return [l.split()[1] for l in log(LOGINCTL_LOG).splitlines() if l.startswith("unlock-session")]


# -------------------------------------------------------------------- suites

def unlocks_suite():
    for shell in (SH, BASH):
        if not shell:
            continue
        name = os.path.basename(shell)
        p = run(DEST, shell=shell, active="7", **{"class": "user"})
        check(p.returncode == 0, "unlocks (%s): status 0" % name, "got %d, %r" % (p.returncode, p.stderr))
        check(unlocked() == ["7"], "unlocks (%s): seat0's active session, once" % name, repr(unlocked()))
        check("show-seat seat0 -p ActiveSession --value" in log(LOGINCTL_LOG),
              "unlocks (%s): asks seat0 for its active session" % name)
        check("physical screen" in p.stdout and DEST in p.stdout,
              "unlocks (%s): reminds that the physical screen is unlocked" % name, repr(p.stdout))
        check(p.stderr == "", "unlocks (%s): nothing on stderr" % name, repr(p.stderr))


def refuses_suite():
    cases = (("no active session", {"active": ""}),
             ("greeter session", {"active": "c1", "class": "greeter"}),
             ("lock-screen class", {"active": "c2", "class": "lock-screen"}))
    for what, fake in cases:
        p = run(DEST, **fake)
        check(p.returncode == 3, "refuses %s: status 3" % what, "got %d" % p.returncode)
        check(unlocked() == [], "refuses %s: nothing unlocked" % what, repr(unlocked()))
        check("nobody is signed in" in p.stderr, "refuses %s: says nobody is signed in" % what,
              repr(p.stderr))
        check(p.stdout == "", "refuses %s: no success message" % what, repr(p.stdout))


def passes_on_suite():
    p = run(DEST, ssh_status="255")
    check(p.returncode == 255, "ssh failure: its status is returned", "got %d" % p.returncode)
    check(p.stdout == "", "ssh failure: no success message", repr(p.stdout))
    p = run(DEST, active="", seat_status="1")
    check(p.returncode == 1 and unlocked() == [] and p.stdout == "",
          "loginctl failure: its status is returned and nothing is unlocked",
          "got %d, %r" % (p.returncode, p.stdout))


def remote_suite():
    run(DEST, active="7", **{"class": "user"})
    args = ssh_args()
    check(len(args) == 3 and args[:2] == ["--", DEST],
          "ssh gets `--`, the destination, then one script argument", repr(args[:2]))
    script = args[-1] if args else ""
    check("$(loginctl show-seat seat0" in script,
          "the command substitution reaches the remote side unexpanded")
    check("'" not in script, "the script holds no single quote")


def arguments_suite():
    cases = (("no argument", ()), ("two arguments", (DEST, "other@host")),
             ("an empty argument", ("",)), ("an option-like destination", ("-oProxyCommand=true",)),
             ("an option-like destination after --", ("--", "-oProxyCommand=true")),
             ("an unknown long option", ("--lock", DEST)))
    for what, args in cases:
        p = run(*args, active="7", **{"class": "user"})
        check(p.returncode == 2 and p.stderr.startswith("usage: remote-unlock user@host")
              and p.stdout == "", "%s: usage on stderr, status 2" % what,
              "got %d, %r" % (p.returncode, p.stderr))
        check(ssh_args() == [], "%s: ssh is not run" % what)
    for flag in ("-h", "--help"):
        p = run(flag)
        check(p.returncode == 0 and p.stdout.startswith("usage: remote-unlock user@host")
              and p.stderr == "" and ssh_args() == [],
              "%s: help on stdout, status 0, ssh is not run" % flag,
              "got %d, %r" % (p.returncode, p.stderr))


def parses_suite():
    for path in (FUNCTION, COMPLETION):
        p = subprocess.run([FISH, "--no-execute", path], check=False, capture_output=True, text=True)
        check(p.returncode == 0, "%s parses" % os.path.relpath(path, REPO), p.stderr[:200])


print("remote-unlock tests (%s)" % os.path.relpath(FUNCTION, REPO))
if not FISH:
    print("  skip  fish is not installed")
    shutil.rmtree(TMP, ignore_errors=True)
    sys.exit(0)
try:
    stub("ssh", SSH_STUB)
    stub("loginctl", LOGINCTL_STUB)
    unlocks_suite()
    refuses_suite()
    passes_on_suite()
    remote_suite()
    arguments_suite()
    parses_suite()
finally:
    shutil.rmtree(TMP, ignore_errors=True)

print("remote-unlock tests: %s" % ("FAILED (%d)" % failures if failures else "all good"))
sys.exit(1 if failures else 0)
