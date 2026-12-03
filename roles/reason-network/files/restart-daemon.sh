#!/bin/sh
# Restart the Reason Network systemd --user unit so it picks up its drop-in, then make sure the
# service daemon holds the engine's lock (coding-agent Q1470, Q1471).
# While the unit is down, an agent's MCP client can start an on-demand daemon that takes the lock
# with the agent's environment (no DO_NOT_TRACK). The service daemon then waits on the lock, so
# that stray is stopped. The lock file alone never decides a signal: its PID must be this user's
# live `~/.reason/bin/reason-network daemon` process. restart-daemon-test.sh checks this.
u=com.reasonmachines.network.service; l="$HOME/.reason/network/daemon.lock"
e="$HOME/.reason/bin/reason-network daemon"
systemctl --user daemon-reload || { echo "reason-network: systemctl --user daemon-reload failed" >&2; exit 1; }
systemctl --user restart "$u" || { echo "reason-network: systemctl --user restart $u failed" >&2; exit 1; }
for _ in $(seq 30); do
  s=$(systemctl --user show -p MainPID --value "$u" 2>/dev/null); [ "$s" = 0 ] && s=
  o=$(cat "$l" 2>/dev/null)
  [ -n "$s" ] && [ "$o" = "$s" ] && exit 0
  if [ -n "$s" ] && [ -n "$o" ]; then
    w=$(ps -o uid= -p "$o" 2>/dev/null | tr -d ' ')
    c=$(ps -o command= -p "$o" 2>/dev/null)
    case "$c" in
      "$e" | "$e "*) [ "$w" = "$(id -u)" ] && kill -TERM "$o" 2>/dev/null ;;
    esac
  fi
  sleep 1
done
echo "reason-network: service daemon ${s:-not running} does not hold $l (lock: ${o:-empty})" >&2
exit 1
