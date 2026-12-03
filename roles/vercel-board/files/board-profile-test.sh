# Self-test for board-profile.sh: `bash board-profile-test.sh && zsh board-profile-test.sh` prints ok.
s=$(cd "$(dirname "$0")" && pwd)/board-profile.sh
t=$(mktemp -d) && cd "$t" || exit 1
mkdir -p repo/sub plain none
printf 'export HINDSIGHT_CHANNEL_ID=x\n[ "$(hostname -s)" = ha ] && export BOARD_PROFILE=Luke BOARD_AVATAR=u/Luke.jpg\n[ "$(hostname -s)" = hb ] && export BOARD_PROFILE=Lucas BOARD_AVATAR=u/Lucas.jpg\n' > repo/.envrc
printf 'layout python\n' > repo/sub/.envrc
printf 'export BOARD_PROFILE=Olivia BOARD_AVATAR=u/Olivia.jpg\n[ "$(hostname -s)" = ha ] && export BOARD_PROFILE=Zed BOARD_AVATAR=u/Zed.jpg' > plain/.envrc
fail=0
check() { # host dir want
  got=$(cd "$t/$2" && HOST=$1.local HOSTNAME=$1 BOARD_PROFILE=Stale BOARD_PROFILE_FILE=x; export HOST HOSTNAME BOARD_PROFILE BOARD_PROFILE_FILE; . "$s"; echo "${BOARD_PROFILE:-none} ${BOARD_AVATAR:-none}")
  [ "$got" = "$3" ] || { echo "FAIL host=$1 dir=$2: got '$got', want '$3'"; fail=1; }
}
check ha repo 'Luke u/Luke.jpg'
check hb repo/sub 'Lucas u/Lucas.jpg'
check hc repo 'none none'
check ha plain 'Zed u/Zed.jpg'
check hb plain 'Olivia u/Olivia.jpg'
check ha none 'none none'
a=$(cd "$t/repo" && BASH_ENV=$s bash -c 'echo "$1 $#"' _ one two)
[ "$a" = 'one 2' ] || { echo "FAIL BASH_ENV kept args: got '$a'"; fail=1; }
cd / && rm -rf "$t"
[ $fail = 0 ] && echo ok
