# Sourced by ~/.zshenv / ~/.bashrc / BASH_ENV (vercel-board role): the board name of the agent working here.
# The nearest .envrc at or above $PWD that has a board line names it. Two line forms, parsed, never run:
#   export BOARD_PROFILE=<Name> BOARD_AVATAR=<url>
#   [ "$(hostname -s)" = <host> ] && export BOARD_PROFILE=<Name> BOARD_AVATAR=<url>
# This host's line beats a plain one. Sets BOARD_PROFILE and BOARD_AVATAR, so every CLI's tool shell
# posts under that name (coding-agent devops/vercel-board/README.md, Q1456). POSIX: zsh and bash.
# No `set --`: under BASH_ENV it would overwrite the arguments of the script being started.
_bp_d=$PWD _bp_f= _bp_pn= _bp_pa= _bp_hn= _bp_ha=
_bp_h=${HOST:-${HOSTNAME:-}}; _bp_h=${_bp_h%%.*}
while [ -n "$_bp_d" ] && [ -z "$_bp_f" ]; do
  if [ -f "$_bp_d/.envrc" ]; then
    while read -r _bp_1 _bp_2 _bp_3 _bp_4 _bp_5 _bp_6 _bp_7 _bp_8 _bp_9 _bp_10 || [ -n "$_bp_1" ]; do
      case "$_bp_1|$_bp_2|$_bp_3" in
        'export|BOARD_PROFILE='*'|BOARD_AVATAR='*)
          _bp_f=$_bp_d/.envrc _bp_pn=${_bp_2#BOARD_PROFILE=} _bp_pa=${_bp_3#BOARD_AVATAR=} ;;
        '[|"$(hostname|-s)"')
          case "$_bp_4|$_bp_6|$_bp_7|$_bp_8|$_bp_9|$_bp_10" in
            '=|]|&&|export|BOARD_PROFILE='*'|BOARD_AVATAR='*)
              _bp_f=$_bp_d/.envrc
              if [ "$_bp_5" = "$_bp_h" ]; then _bp_hn=${_bp_9#BOARD_PROFILE=} _bp_ha=${_bp_10#BOARD_AVATAR=}; fi ;;
          esac ;;
      esac
    done < "$_bp_d/.envrc"
  fi
  _bp_d=${_bp_d%/*}
done
[ -n "$_bp_hn" ] && _bp_pn=$_bp_hn _bp_pa=$_bp_ha
if [ -n "$_bp_pn" ]; then
  export BOARD_PROFILE="$_bp_pn" BOARD_AVATAR="$_bp_pa" BOARD_PROFILE_FILE="$_bp_f"
elif [ -n "${BOARD_PROFILE_FILE:-}" ]; then
  # Set by this file in another folder and inherited here: drop it rather than post under that name.
  unset BOARD_PROFILE BOARD_AVATAR BOARD_PROFILE_FILE
fi
unset _bp_d _bp_f _bp_h _bp_pn _bp_pa _bp_hn _bp_ha _bp_1 _bp_2 _bp_3 _bp_4 _bp_5 _bp_6 _bp_7 _bp_8 _bp_9 _bp_10
