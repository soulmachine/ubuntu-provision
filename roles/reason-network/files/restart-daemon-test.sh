#!/bin/bash
# Self-test for restart-daemon.sh: a real stray is stopped, the service daemon is kept, a stale or
# unrelated lock PID is never signalled, and the script fails clearly when the service never takes
# the lock. systemctl and sleep are stubs; the daemons are real processes. Prints "ok".
# Usage: restart-daemon-test.sh [path/to/restart-daemon.sh]
set -u
script=${1:-$(cd "$(dirname "$0")" && pwd)/restart-daemon.sh}
real_sleep=$(command -v sleep)
pids=(); dirs=()
trap 'kill "${pids[@]}" 2>/dev/null; rm -rf "${dirs[@]}"' EXIT
fail() { echo "FAIL: $*" >&2; exit 1; }

# run <case> <lock-holder: svc|stray|stale|other|none> <service: up|down>; sets rc, err, and the pids.
run() {
  T=$(mktemp -d); dirs+=("$T"); mkdir -p "$T/bin" "$T/.reason/network"
  E="$T/.reason/bin/reason-network daemon"
  bash -c "exec -a '$E --service' $real_sleep 60" & svc=$!
  bash -c "exec -a '$E' $real_sleep 60" & stray=$!
  $real_sleep 60 & other=$!
  pids+=("$svc" "$stray" "$other")
  [ "$3" = up ] && echo "$svc" > "$T/svc"
  case "$2" in
    svc) echo "$svc" ;; stray) echo "$stray" ;; other) echo "$other" ;;
    stale) bash -c 'echo $$' ;; none) : ;;
  esac > "$T/.reason/network/daemon.lock"
  # The service daemon takes the lock once no live process holds it, as the engine's lock does.
  cat > "$T/bin/systemctl" <<EOF
#!/bin/sh
[ "\$2" = show ] || exit 0
[ -f "$T/svc" ] || { echo 0; exit 0; }
l="$T/.reason/network/daemon.lock"; o=\$(cat "\$l")
{ [ -n "\$o" ] && kill -0 "\$o" 2>/dev/null; } || cat "$T/svc" > "\$l"
cat "$T/svc"
EOF
  printf '#!/bin/sh\nexec %s 0.05\n' "$real_sleep" > "$T/bin/sleep"
  chmod +x "$T/bin/systemctl" "$T/bin/sleep"
  err=$(HOME="$T" PATH="$T/bin:$PATH" sh "$script" 2>&1 >/dev/null); rc=$?
  $real_sleep 0.2
}
alive() { kill -0 "$1" 2>/dev/null; }

run managed svc up
[ "$rc" = 0 ] || fail "managed: rc $rc ($err)"; alive "$svc" || fail "managed: service daemon was signalled"

run stray stray up
[ "$rc" = 0 ] || fail "stray: rc $rc ($err)"; alive "$stray" && fail "stray: on-demand daemon still runs"
alive "$svc" || fail "stray: service daemon was signalled"

run stale stale up
[ "$rc" = 0 ] || fail "stale: rc $rc ($err)"; alive "$svc" && alive "$stray" && alive "$other" || fail "stale: something was signalled"

run unrelated other up
[ "$rc" = 1 ] || fail "unrelated: rc $rc, want 1"; alive "$other" || fail "unrelated: a non-Reason process was signalled"
case "$err" in *"does not hold"*) ;; *) fail "unrelated: unclear error: $err" ;; esac

run never none down
[ "$rc" = 1 ] || fail "never: rc $rc, want 1"; case "$err" in *"not running"*) ;; *) fail "never: unclear error: $err" ;; esac
alive "$stray" && alive "$other" || fail "never: something was signalled"

echo ok
