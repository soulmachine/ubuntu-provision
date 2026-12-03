# Sourced by ~/.zshenv / ~/.bashrc (vercel-board role): the board name of the agent working here.
# The nearest .board-profile at or above $PWD holds lines `<host|*> <Name> <avatar-url>`; this
# host's line beats `*`. Sets BOARD_PROFILE and BOARD_AVATAR, so every CLI's tool shell posts
# under that name (coding-agent devops/vercel-board/README.md, Q1452). POSIX: zsh and bash.
_bp_d=$PWD _bp_f=
while [ -n "$_bp_d" ]; do
  if [ -f "$_bp_d/.board-profile" ]; then _bp_f=$_bp_d/.board-profile; break; fi
  _bp_d=${_bp_d%/*}
done
_bp_h=${HOST:-${HOSTNAME:-}}; _bp_h=${_bp_h%%.*}
_bp_n= _bp_a=
if [ -n "$_bp_f" ]; then
  while read -r _bp_k _bp_x _bp_y; do
    if [ "$_bp_k" = "$_bp_h" ]; then _bp_n=$_bp_x _bp_a=$_bp_y; break; fi
    if [ "$_bp_k" = '*' ] && [ -z "$_bp_n" ]; then _bp_n=$_bp_x _bp_a=$_bp_y; fi
  done < "$_bp_f"
fi
if [ -n "$_bp_n" ]; then
  export BOARD_PROFILE="$_bp_n" BOARD_AVATAR="$_bp_a" BOARD_PROFILE_FILE="$_bp_f"
elif [ -n "${BOARD_PROFILE_FILE:-}" ]; then
  # Set by this file in another folder and inherited here: drop it rather than post under that name.
  unset BOARD_PROFILE BOARD_AVATAR BOARD_PROFILE_FILE
fi
unset _bp_d _bp_f _bp_h _bp_n _bp_a _bp_k _bp_x _bp_y
