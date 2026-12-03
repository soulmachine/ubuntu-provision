# Sourced by the vercel-board block in ~/.zshenv / ~/.bashrc: the board name for every coding CLI
# (coding-agent devops/vercel-board/README.md, Q1453, Q1456). POSIX: zsh and bash.
. "$HOME/.config/vercel-board/board-profile.sh"
# bash -c tool shells (pi, kimi, hermes, dsh, cline, dima) read no rc file, only BASH_ENV; keep one set elsewhere.
[ -n "${BASH_ENV:-}" ] || export BASH_ENV="$HOME/.config/vercel-board/board-profile.sh"
# zsh redoes the lookup on cd, so a CLI started there (omp, crush: no rc, no BASH_ENV) inherits the right name.
if [ -n "${ZSH_VERSION:-}" ]; then
  _vb_profile() { . "$HOME/.config/vercel-board/board-profile.sh"; }
  autoload -Uz add-zsh-hook && add-zsh-hook chpwd _vb_profile
fi
