#!/bin/sh
# Invoked under its own name for the authored command, and as `bun` from its PATH.
if [ "${0##*/}" != bun ]; then
    DYN_BUN_EXE=$(command -v bun) || exec "$@"
    export DYN_BUN_EXE
    if ! shim=$(mktemp -d /tmp/daodan-bun.XXXXXX); then
        printf '%s\n' 'DAODAN-BUN-UNOBSERVED socket' >&2
        exec "$@"
    fi
    trap 'rm -f -- "$shim/bun"; rmdir -- "$shim"' EXIT INT TERM
    cp -- "$0" "$shim/bun" && chmod +x "$shim/bun" || exit 70
    PATH="$shim:$PATH" "$@"
    exit "$?"
fi

if [ "${1-}" != test ]; then
    exec "$DYN_BUN_EXE" "$@"
fi

without_recording() {
    printf 'DAODAN-BUN-UNOBSERVED %s\n' "$1" >&2
    shift
    exec "$DYN_BUN_EXE" "$@"
}

if [ -n "${BUN_INSPECT-}${BUN_INSPECT_CONNECT_TO-}" ]; then
    without_recording debugger "$@"
fi
case " ${BUN_OPTIONS-} " in
    *' --inspect'*) without_recording debugger "$@" ;;
    *' --parallel '*|*' --parallel='*) without_recording parallel "$@" ;;
esac
for arg in "$@"; do
    case "$arg" in
        --) break ;;
        --inspect*) without_recording debugger "$@" ;;
        --parallel=1) ;;
        --parallel|--parallel=*) without_recording parallel "$@" ;;
    esac
done

private=$(mktemp -d /tmp/daodan-bun.XXXXXX) || without_recording socket "$@"
DYN_BUN_SOCKET="$private/inspector.sock"
export DYN_BUN_SOCKET
trap 'rm -f -- "$DYN_BUN_SOCKET"; rmdir -- "$private"' EXIT INT TERM
shift
preload=/daodan/state/in/javascript_record_bun.cjs
for arg do
    shift
    if [ "$arg" = -- ] && [ -n "$preload" ]; then
        set -- "$@" --preload "$preload"
        preload=
    fi
    set -- "$@" "$arg"
done
[ -z "$preload" ] || set -- "$@" --preload "$preload"
"$DYN_BUN_EXE" test "--inspect=ws+unix://$DYN_BUN_SOCKET" "$@"
