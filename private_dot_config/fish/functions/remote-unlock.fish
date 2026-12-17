function remote-unlock --description 'Unlock the GNOME screen of a remote Linux machine over ssh'
    set -l usage "usage: remote-unlock user@host  (see --help)"

    # An unknown option is most likely a destination typed with a leading dash;
    # answer with the usage line instead of argparse's own message.
    argparse (fish_opt -s h -l help) -- $argv 2>/dev/null
    or begin
        echo $usage >&2
        return 2
    end

    if set -q _flag_help
        echo "usage: remote-unlock user@host"
        echo
        echo "options:"
        echo "  -h, --help     show this message"
        echo
        echo "Unlocks the session that is signed in at the remote machine's own"
        echo "screen and keyboard (seat0), so that a desktop-sharing client can"
        echo "connect to it. The same session is unlocked for anyone standing in"
        echo "front of the machine: lock it again when you are done."
        echo
        echo "Fails with status 3 when nobody is signed in there (the machine is at"
        echo "its login screen); any other failure is ssh's own status."
        return 0
    end

    # `--` lets a dash-led word through argparse, and ssh would read it as an
    # option (-oProxyCommand=... runs a local command), so refuse it here.
    if test (count $argv) -ne 1; or test -z "$argv[1]"; or string match -q -- '-*' $argv[1]
        echo $usage >&2
        return 2
    end
    set -l destination $argv[1]

    # Runs on the remote machine, in its login shell. Single-quoted so that
    # fish expands nothing: every $ and $(...) here belongs to the remote side.
    # Keep it POSIX sh and free of single quotes.
    #
    # Class is checked because at the login screen seat0 still has an active
    # session, the display manager's greeter. Unlocking that does nothing and
    # exits 0, which would report success with nobody signed in.
    set -l remote_script '
session=$(loginctl show-seat seat0 -p ActiveSession --value) || exit
if [ -z "$session" ]; then
    echo "remote-unlock: nobody is signed in on seat0 (no active session)" >&2
    exit 3
fi
class=$(loginctl show-session "$session" -p Class --value) || exit
if [ "$class" != user ]; then
    echo "remote-unlock: nobody is signed in on seat0 (the active session is class: $class)" >&2
    exit 3
fi
loginctl unlock-session "$session"
'

    # Not captured and stdin left alone, so ssh can still ask for a password or
    # a host-key confirmation on the terminal.
    command ssh -- $destination $remote_script
    or return

    echo "remote-unlock: unlocked $destination. Its physical screen is unlocked too; lock it again when you are done."
end
