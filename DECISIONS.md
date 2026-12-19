<!-- AI-maintained, append-only -->

## Q1 — interactive/catch-up — gate-resolution

**Question:** This repo was ported from macbook-provision at its commit 78b8cbe (2026-06-18) and upstream is now 367 commits ahead. Which Ubuntu release and which hosts does the catch-up target?
**Options considered:** keep the README's 24.04 LTS claim / target 26.04 LTS, the release both real Ubuntu hosts run
**Chosen:** Ubuntu 26.04 LTS on amd64. The hosts are supermicro (personal) and dev-server-frank (Nickel company host). arm64 stays only where a role already handles it.
**Decided-by:** human
**Justification:** Both hosts report 26.04 in `/etc/os-release` (surveyed 2026-10-11). Nothing in the fleet runs 24.04.
**Outcome:** applied
**Ref:** (pending)

## Q2 — interactive/catch-up — tradeoff

**Question:** How to catch up: port each upstream change role by role, or re-port from upstream HEAD from scratch?
**Options considered:** role-by-role translated port, one commit per role or topic citing the upstream hashes / re-port from scratch
**Chosen:** Role by role on `main`, one commit per role or topic, each message naming the upstream commits it ports. The first commit is the already-staged CLAUDE.md to AGENTS.md rename. AGENTS.md records the upstream commit the repo is synced to (321660b, upstream HEAD on 2026-10-11) so the next catch-up starts from a known baseline. Pushed only after the end-to-end run passes.
**Decided-by:** human
**Justification:** Keeps this repo's own fixes and makes each commit reviewable against a named upstream commit. The sync marker replaces the archaeology this catch-up needed.
**Outcome:** applied
**Ref:** (pending)

## Q3 — interactive/catch-up — deviation

**Question:** Upstream deleted beads, gemini, openclaw, ralph-tui and scrapy. This repo still has all five. Delete them here too?
**Options considered:** delete all five / keep gemini, which this repo installs with npm, so upstream's Homebrew reason does not apply
**Chosen:** Delete all five. Also delete the moshi and cc-switch skip-stubs under Q4.
**Decided-by:** human
**Justification:** Upstream's reasons: beads and ralph-tui unwanted (b1873f0), gemini's formula disabled (bbb3f7d, upstream Q38), openclaw crash-looped and was removed fleet-wide (40b87e3, 79c33bc), scrapy was dead code not in main.yml (9261c50). The user chose to drop gemini as well, knowing the Homebrew reason does not apply here.
**Outcome:** applied
**Ref:** (pending)

## Q4 — interactive/catch-up — deviation

**Question:** The original port kept macOS-only and GUI roles as no-op stubs so main.yml stayed 1:1 with upstream, then commit c53f623 removed six of them outright. What is the rule now, and does the repo install any GUI app?
**Options considered:** restore stubs / keep GUI roles out, no stubs / install the GUI apps that have Linux builds (cc-switch .deb, ghostty apt, IntelliJ and Obsidian snaps, VS Code, Sublime)
**Chosen:** No GUI apps and no stubs. GUI-only and macOS-only roles (cc-switch, ghostty, cmux, intellij-idea, obsidian, apple-container, moshi, cua, the desktop casks) are omitted. main.yml keeps upstream's order for the roles that exist. AGENTS.md says so instead of claiming 1:1.
**Decided-by:** human
**Justification:** The user first asked to keep GUI roles (round 2), then reversed to no GUI installs at all (round 4, reading A) because the hosts are used over ssh. supermicro has GNOME installed, but nothing in the repo targets a desktop session.
**Outcome:** applied
**Ref:** (pending)

## Q5 — interactive/catch-up — gate-resolution

**Question:** Upstream added DECISIONS.md, `docs/`, per-role READMEs, `scripts/` checks and a `.pre-commit-config.yaml`. Adopt them here?
**Options considered:** adopt all, translated / adopt only DECISIONS.md
**Chosen:** Adopt all, translated to Ubuntu. DECISIONS.md starts at Q1 for this repo. `docs/` gets writing-roles and secrets but no host-facts (Q9). `.yamllint` is dropped, as upstream has none. The two ansible-lint rules this repo skipped (`var-naming[no-role-prefix]`, `literal-compare`) are fixed instead of skipped. This repo's commit 902fa6c, which put `check_mode: false` on 40 install tasks, is reverted so only read-only probes carry the flag and a dry run installs nothing.
**Decided-by:** human
**Justification:** The user's global instructions already require decision logging. The README role-table check catches the drift the repo already had. Upstream's `--check` rule (docs/writing-roles.md) is the opposite of 902fa6c.
**Outcome:** applied
**Ref:** (pending)

## Q6 — interactive/catch-up — gate-resolution

**Question:** Where and how is the catch-up validated end to end?
**Options considered:** a fresh Ubuntu 26.04 container on the Mac, as the original port did / supermicro
**Chosen:** supermicro. Push a work branch, clone it to `~/github.com/soulmachine/ubuntu-provision` there, run `bootstrap.sh`, run the full play twice with the second run at `changed=0`, then fast-forward `main`, push, and switch that clone to `main`.
**Decided-by:** human
**Justification:** supermicro is the box the repo exists for, and the user named it. Known risks noted at the time: its jammy-era third-party apt sources could break `apt update`, and its nvm and mise both manage node in interactive shells.
**Outcome:** applied
**Ref:** (pending)

## Q7 — interactive/catch-up — gate-resolution

**Question:** Three adjacent things could be pulled in: the Arch host mac-mini-2018-omarchy, enrolling the Ubuntu hosts in the nightly `update-packages` sweep on mac-mini-m6, and a first run on dev-server-frank.
**Options considered:** include any of them / leave all three out
**Chosen:** All three out. The repo stays Ubuntu-only with no package-manager abstraction. Sweep enrollment is a `~/coding-agent` change. dev-server-frank is a company host with its own credential rules, and its first run is a separate step the user triggers.
**Decided-by:** human
**Justification:** The Arch host is not Ubuntu. The other two touch other repos or another company's host.
**Outcome:** applied
**Ref:** (pending)

## Q8 — interactive/catch-up — gate-resolution

**Question:** Upstream added 13 roles since the port. Which ones belong on an Ubuntu host?
**Options considered:** per role: adopt as-is / adopt with translation / skip
**Chosen:** Adopt dotenv, mise, agent-sync (GitHub release tarball instead of brew), claude-extras, typesafe, kimi-code, omp, pi, hermes, ponytail, agent-reach (without its OpenCLI task, which needs a Chrome extension click), and paseo (npm CLI plus a systemd user unit with linger, the Linux analogue of upstream's LaunchAgent). Skip cua (macOS TCC and a CuaDriver app) and host-facts (Q9).
**Decided-by:** human
**Justification:** The hermes, kimi-code and agent-sync installers all ship Linux x64 builds (checked 2026-10-11). Upstream's paseo README already describes the non-macOS install path.
**Outcome:** applied
**Ref:** (pending)

## Q9 — interactive/catch-up — deviation

**Question:** Upstream's host-facts role gates hermes, ponytail and paseo on `mac_is_always_on`, a MacBook blacklist read from `system_profiler`. What is the Linux rule?
**Options considered:** a DMI form-factor rule, fail-open like upstream / no gate at all
**Chosen:** No host-facts role. Linux hosts count as always-on, so hermes, ponytail and paseo install unconditionally. Upstream's docs/host-facts.md is not ported.
**Decided-by:** human
**Justification:** The user ruled that every Linux machine in the fleet is a server that stays up.
**Outcome:** applied
**Ref:** (pending)

## Q10 — interactive/catch-up — deviation

**Question:** This repo's oh-my-zsh role switches the login shell to zsh and owns the shell wiring, and every upstream role writes its aliases and inits to `~/.zshrc` or `~/.zshenv`. Keep zsh?
**Options considered:** keep oh-my-zsh and zsh / Ubuntu's built-in bash with a small CLI stack, as Omarchy does
**Chosen:** bash. The oh-my-zsh role is replaced by a `bash` role in the same main.yml slot that installs starship, zoxide and fzf from apt and appends their bash inits plus `mise activate bash` to `~/.bashrc`. No oh-my-zsh, no atuin, no zsh plugins. Every other role's zsh touch becomes a bash one: the yolo aliases, the herdr wrapper and the direnv hook go to `~/.bashrc`, omp completions use bash, paseo's unit runs `bash -lc`.
**Decided-by:** human
**Justification:** The user asked for the built-in bash plus starship, zoxide and fzf, "just like Omarchy". supermicro already runs bash, and its gateway and token exports live in `~/.bashrc`, so no fleet-tool re-run is needed. Ubuntu 26.04 ships all three from apt.
**Outcome:** applied
**Ref:** (pending)

## Q11 — interactive/catch-up — gate-resolution

**Question:** Upstream's dotenv role exports `.env` into `~/.zshenv`, the one file every zsh reads. Where does the bash port write?
**Options considered:** `~/.profile` / `~/.bashrc` above Ubuntu's non-interactive guard / `~/.bashrc` at the end
**Chosen:** `~/.bashrc` above the `case $- in` guard, validated with `bash -n` before the write, with ubuntu-provision markers.
**Decided-by:** human
**Justification:** Ubuntu's bash reads `~/.bashrc` for `ssh host 'cmd'`, but the stock file returns early for non-interactive shells, so an export appended at the end never reaches a non-interactive run. jev-fleet-host.py already inserts above that guard on supermicro, so this follows the fleet's precedent. `~/.profile` is read by login shells only.
**Outcome:** applied
**Ref:** (pending)

## Q12 — interactive/catch-up — tradeoff

**Question:** claude-mem now asserts the CLIPROXY variables, and agent-reach and pi call the claude-gw wrapper. Those come from the gateway on mac-mini-m2 (`gateway/cliproxy-tier`), not from the playbook. Port verbatim, or make the gateway blocks optional?
**Options considered:** verbatim, fail loudly without the gateway / skip the blocks when the variables are absent
**Chosen:** Verbatim.
**Decided-by:** human
**Justification:** Both Ubuntu hosts are already in cliproxy-tier's host list, and supermicro has the variables, the wrappers and the 8317 tunnel live. An optional branch would hide a broken gateway.
**Outcome:** applied
**Ref:** (pending)

## Q13 — interactive/catch-up — gate-resolution

**Question:** Upstream renamed `GH_TOKEN` to `GITHUB_TOKEN`, moved the PAT out of `.env`, replaced the Tailscale PAT with an OAuth client pair, and added `TYPESAFE_API_KEY`. Follow?
**Options considered:** follow upstream exactly / keep this repo's `.env.example`
**Chosen:** Follow upstream. `.env.example` lists the Tailscale OAuth pair and `TYPESAFE_API_KEY`, no GitHub token. The github role reads `GITHUB_TOKEN` from the environment with a `gh auth token` fallback. supermicro needs no `.env` for its first run because its secrets are already exported from `~/.bashrc`.
**Decided-by:** human
**Justification:** Matches upstream docs/secrets.md and the fleet's gh-token-fleet and jev-fleet tools, which already write supermicro's `~/.bashrc`.
**Outcome:** applied
**Ref:** (pending)

## Q14 — interactive/catch-up — gate-resolution

**Question:** Upstream's homebrew role runs `brew upgrade` every play and raises a failure in post_tasks. Should the apt role upgrade packages?
**Options considered:** no upgrade, leave it to unattended-upgrades / `apt full-upgrade` plus autoremove with the same deferred failure
**Chosen:** `apt full-upgrade` plus autoremove at the top of the apt role, failure recorded as a fact and raised in post_tasks. A kernel update still needs a manual reboot.
**Decided-by:** human
**Justification:** The user corrected my assumption that supermicro is shared. It is a personal asset, so the playbook may upgrade it like `brew upgrade` does on the Macs.
**Outcome:** applied
**Ref:** (pending)

## Q15 — interactive/catch-up — gate-resolution

**Question:** Upstream's main.yml defers failures (skills partial failures, wiring, adopt refusals, paseo daemon down) to post_tasks so one broken role does not skip the rest. Adopt?
**Options considered:** adopt for the roles this repo has / fail inline
**Chosen:** Adopt for the apt upgrade (Q14), the skills failures and the paseo daemon.
**Decided-by:** human
**Justification:** Same reason as upstream: a sweep's only success test is `failed=0` in the recap, and a deferred failure keeps that signal without hiding the roles after it.
**Outcome:** applied
**Ref:** (pending)

## Q16 — interactive/catch-up — gate-resolution

**Question:** Q10 and Q11 settle that the shell is bash and that dotenv writes above `~/.bashrc`'s interactive guard. Where do the other startup lines go, and does bootstrap's uv-managed Python shadow the distro `python3`?
**Options considered:** every line at the end of `~/.bashrc`, as the old bootstrap did / PATH lines above the guard and interactive lines at the end / `uv python install --default` as upstream, or without the shim
**Chosen:** The two PATH lines (`~/.local/bin`, mise shims) go above the guard, written by bootstrap.sh and kept by the mise role with `insertbefore`. `mise activate bash`, the direnv hook, the uv completions, the aliases and the shell and omarchy `source` lines go at the end. bootstrap installs Python 3.14 without `--default`, so `/usr/bin/python3` keeps its name and its python3-apt bindings.
**Decided-by:** agent
**Justification:** Ubuntu's stock `~/.bashrc` returns at `case $- in` for every non-interactive shell, and `ssh host 'cmd'` runs exactly such a shell. Upstream's split is the same (shims in `~/.zprofile`, activation in `~/.zshrc`). A `python3` shim ahead of the distro interpreter would break `import apt` for anything that calls bare `python3`, while Ansible's own interpreter discovery does not use PATH. Mirrors supermicro's existing layout, where jev-fleet-host.py already writes above the guard.
**Outcome:** assumed
**Ref:** (pending)

## Q17 — interactive/catch-up — gate-resolution

**Question:** Upstream's omarchy role ports Omarchy's bash files to zsh and installs `try`. What does the bash version deploy?
**Options considered:** copy upstream's zsh port back to bash / copy Omarchy's files as shipped from the Arch host, choosing which to deploy
**Chosen:** Copied as shipped from `/usr/share/omarchy/default/bash` on mac-mini-2018-omarchy (Omarchy 4.0.0.alpha, 2026-10-11). Deployed: envs (minus BROWSER, the locale block and the PATH append), aliases (minus `a`, which runs omarchy-agent), functions, and fns/compression, herdr, rsyncing, ssh-port-forwarding, ssh-reconnect, tmux, worktrees, with upstream's one-line `$editor_pane` fix in tmux. Not deployed: shell and inputrc (the shell role deploys those two under `~/.config/bash`), init (mise and the three tool hooks have their own roles; `try` is not installed, it needs Ruby), completions (the `omarchy` command), env-bootstrap, fns/drives (omarchy-drive-select). Packages: eza, bat with a `batcat` symlink, neovim, gum, inotify-tools, rsync.
**Decided-by:** agent
**Justification:** Omarchy is bash, so the originals need no porting and the next refresh is a plain diff against that directory. rsyncing is Linux-native and costs one apt package; drives calls an Omarchy-only helper.
**Outcome:** assumed
**Ref:** (pending)

## Q18 — interactive/catch-up — deviation

**Question:** Q10 named the replacement for oh-my-zsh a `bash` role. Upstream's commit 2619275 of the same day names its two roles `shell` and `omarchy`. Which names does this repo use?
**Options considered:** `bash`, as agreed in the interview / `shell` and `omarchy`, as upstream
**Chosen:** `shell` and `omarchy`, in upstream's main.yml positions.
**Decided-by:** agent
**Justification:** The user asked for the shell "just like Omarchy" and then asked me to read upstream's latest commits, which introduced exactly that split. Matching the names keeps every future catch-up a one-to-one diff.
**Outcome:** assumed
**Ref:** (pending)

## Q19 — interactive/catch-up — deviation

**Question:** Upstream's codex role now takes the CLI bundled inside ChatGPT.app (d05ab3f, upstream Q197/Q200). What installs codex here?
**Options considered:** a Linux ChatGPT desktop build (none exists) / keep this repo's npm install
**Chosen:** npm `@openai/codex` with `state: latest`; the module's own installed-versus-latest comparison is the change signal. The open-pstack marketplace, the `codex-yolo` alias and the `no_log` on `~/.codex/config.toml` are ported.
**Decided-by:** agent
**Justification:** There is no ChatGPT desktop app on Linux, and upstream's reason for leaving npm (a Gatekeeper prompt from the cask's `codex completion`) is macOS-only.
**Outcome:** assumed
**Ref:** (pending)

## Q20 — interactive/catch-up — tradeoff

**Question:** agent-sync comes from a Homebrew tap upstream. How does the Ubuntu role find and verify the latest release without spending the GitHub API budget?
**Options considered:** the releases API with the `gh auth token` fallback / the `releases/latest` redirect plus `SHA256SUMS.txt`
**Chosen:** Read the version from the `Location` header of `releases/latest` (`uri` with `follow_redirects: none`), fetch the linux-x64 or linux-arm64 tarball with `get_url checksum: sha256:<SHA256SUMS.txt url>`, and install only when the version differs from `agent-sync --version`.
**Decided-by:** agent
**Justification:** The unauthenticated API returned 403 from mac-mini-m6 while this was written (rate limit spent); the redirect has no limit and needs no token, and the checksum file covers integrity. supermicro's hand-installed 1.2.0 converges without a reinstall.
**Outcome:** assumed
**Ref:** (pending)

## Q21 — interactive/catch-up — gate-resolution

**Question:** Upstream's paseo role owns a launchd LaunchAgent. How does the daemon run on Ubuntu from boot, on a box nobody logs into?
**Options considered:** a system unit running as the user / a `systemd --user` unit with lingering / a cron `@reboot`
**Chosen:** `files/paseo.service` as a user unit running `bash -lc "exec paseo daemon run"`, `loginctl enable-linger <user>` under `become` gated on `loginctl show-user`, and `systemd_service scope: user` with `XDG_RUNTIME_DIR=/run/user/<uid>` so Ansible reaches the user bus.
**Decided-by:** agent
**Justification:** Ansible tasks inherit no user bus, and without lingering a user manager exists only while a session does. A user unit keeps the daemon under the user's own environment and mise shims, as the LaunchAgent's `zsh -lc` does on macOS. Known risk: right after lingering is first enabled the user manager can be slow to appear, and the first `systemctl --user` call can fail; a re-run converges.
**Outcome:** assumed
**Ref:** (pending)

## Q22 — interactive/catch-up — tradeoff

**Question:** The ported skills and claude-code comments cite upstream DECISIONS numbers (Q81, Q139-Q155, Q193-Q205) that collide with this repo's own numbering. Rewrite them?
**Options considered:** rewrite every citation / one header line per file saying the Q-numbers refer to upstream's DECISIONS.md
**Chosen:** One header line per file; the prose stays as upstream wrote it. The same applies to the `remoteControlAtStartup: true` settings key, ported verbatim as part of the full claude-code settings merge.
**Decided-by:** agent
**Justification:** Rewriting dozens of citations would make the next catch-up diff noisy for no information gain. The remote-control key is one line to delete if a server should not start that surface in every session.
**Outcome:** assumed
**Ref:** (pending)

## Q23 — interactive/catch-up — gate-resolution

**Question:** Four small calls made while porting the group A roles: the python role's whisper gate, the herdr pane-title wrapper, the tailscale GUI gates, and the go role's upgrade step.
**Options considered:** per item: drop whisper / keep it on arm; `$HOST` / `${HOSTNAME%%.*}`; keep the GUI gates in some form / drop them; add `mise upgrade go` / match upstream
**Chosen:** whisper stays, gated on `architecture in ['arm64', 'aarch64']` because Linux reports `aarch64`; the `herdr()` wrapper is a `blockinfile` in `~/.bashrc` with its own marker, using `${HOSTNAME%%.*}` since bash has no `$HOST`; the Network Extension and CLI-launcher gates are dropped outright, the systemd enable is the only daemon step; go keeps upstream's asymmetry (no `mise upgrade go`, `@latest` re-resolves on every `mise use`). The python role's `--force` heal path will report supermicro's pip-era tools in `~/.local/bin` as changed once.
**Decided-by:** agent
**Justification:** Each keeps the role in step with upstream at zero cost on amd64, or has no Linux equivalent to port.
**Outcome:** assumed
**Ref:** (pending)

## Q24 — interactive/catch-up — gate-resolution

**Question:** The end-to-end run on supermicro (2026-10-11) was meant to finish with a second play at `changed=0`. It finished at `failed=0, changed=2`, both in the skills role: the store fingerprint and the `agent-sync sync` that follows it. Is that a role defect or a real change?
**Options considered:** accept as-is / treat the fingerprint as volatile and gate it / measure
**Chosen:** measured. A third run of the skills role alone, with sha256 snapshots of `~/.agents/skills` taken outside Ansible before and after, reported `changed=0` and no file differed. So the two changes were upstream skill content moving between run 1 (13:36) and run 2 (13:40), which the role is designed to pull down and report. Accepted; nothing changed in the role.
**Decided-by:** agent
**Justification:** The role refreshes every source on every play by design (upstream 244db02); a `changed` on a real upstream edit is the signal, not noise. Gating it away would hide the one mechanism that keeps skills current.
**Outcome:** validated
**Ref:** a7e905b..de6b37f (the catch-up), run logs `~/ubuntu-provision-run{1,2}.log` on supermicro

## Q25 — interactive/dev-server-frank — hard-to-undo

**Question:** dev-server-frank was a zsh host: oh-my-zsh as a real clone, and the fleet-managed cliproxy and jev export blocks in `~/.zshenv`, which bash never reads. The shell role switches the login shell to bash and removes oh-my-zsh, so after the first play every `ssh dev-server-frank 'cmd'` would lose the gateway and jev keys. How does a zsh host migrate?
**Options considered:** keep zsh on that host (contradicts "the shell is bash") / teach the shell role to move fleet-managed blocks (host-specific knowledge the repo should not carry) / move the blocks by hand before the play and retire `~/.zshenv` after it / leave `~/.zshenv` in place (the fleet tools prefer it while it exists, so `~/.bashrc` would go stale on the next key rotation)
**Chosen:** by hand, before the play: copy the cliproxy block verbatim and wrap the jev exports in the `# --- jev-browser-use-mcp (managed) ---` markers the tools write in bash mode, insert both above the `case $- in` guard, `bash -n`, mode 600, keep `~/.bashrc.bak-20261011`. Run the play under `bash -lc`. After the play: rename `~/.zshenv` to `~/.zshenv.bak-20261011` so the fleet tools fall back to `~/.bashrc`, and record the host as a bash host in `~/.agents/docs/shell-startup.md` and `jev-fleet.md` (dot-agents 8d506ef).
**Decided-by:** agent
**Justification:** The repo cannot know which blocks a fleet tool owns, and the markers are the only contract those tools have; replicating them keeps the next key rotation working without a re-run of cliproxy-tier or jev-fleet.
**Outcome:** validated: run 1 `failed=0`; a fresh non-login ssh command sees all eight exports, claude-gw, node and agent-sync. The migration also exposed the above-guard blind spot fixed in e97fe97.
**Ref:** e97fe97, dot-agents 8d506ef

## Q26 — interactive/dev-server-frank — gate-resolution

**Question:** The end-to-end run on dev-server-frank (2026-10-11) was meant to end at `changed=0` on the second play. It ended at `failed=0, changed=3`: the task that makes Claude Code's transcript directories private, and the skills pair (fingerprint plus fan-out), the same pair supermicro showed on its second play (Q24). Defect or convergence?
**Options considered:** accept at face value / measure a third play with checksum snapshots around it and a skills-only pass after it
**Chosen:** measured. The third full play reported `changed=0`, the skills-only pass after it `changed=0`, and both sha256 diffs of `~/.agents/skills` were empty, so no role rewrites a store directory another role owns. The privacy task changed once because the directories it protects exist only after later roles ran `claude` for the first time. The skills pair changed on the second play of both hosts and on neither third play; whether that is upstream content moving twice (Q24's reading) or a one-time second-run effect of the installer is not settled, and it converges either way. Accepted.
**Decided-by:** agent
**Justification:** Three consecutive plays with the last at `changed=0`, plus empty content diffs, is a stronger idempotency check than the two-play rule asked for; nothing remains to fix in the roles. Two real defects the run did expose are fixed in the repo: the above-guard PATH blind spot (e97fe97) and kimi's installer writing to the `$SHELL` startup file (872875b).
**Outcome:** validated
**Ref:** e97fe97, 872875b, run logs `~/ubuntu-provision-run{1,2,3}.log` on dev-server-frank

## Q27 — interactive/purelymail-cli — gate-resolution

**Question:** How does the `purelymail` CLI (github.com/soulmachine/purelymail, Frank's Rust tool for the Purelymail API) reach every personal host, and where do its credentials live?
**Options considered:** `cargo install purelymail` on each host / a role that installs the GitHub release tarball into `~/.local/bin` / by hand over ssh with nothing in the playbook
**Chosen:** A `purelymail` role modelled on ubuntu-provision's `agent-sync` role: resolve the newest release from the releases/latest redirect, download the tarball for the host's architecture, unpack the one binary into `~/.local/bin`, converge on the reported version. No cargo needed. The two tokens, `PURELYMAIL_API_TOKEN` and `CARGO_REGISTRY_TOKEN`, are free-standing exports placed by hand in ~/.profile (mode 600, outside the dotenv managed block, like `GITHUB_TOKEN`), so the role never touches credentials and the dotenv role cannot clobber them.
**Decided-by:** human
**Justification:** Frank chose the token files on 2026-10-11 (`~/.zshenv` on macOS, `~/.profile` on Linux). The tarball avoids a Rust toolchain on hosts that have none (supermicro, mac-mini-2018-omarchy) and a minute of compile on the rest.
**Outcome:** applied
**Ref:** purelymail DECISIONS Q30, release v0.1.0

## Q28 — interactive/email-role — gate-resolution

**Question:** How do the Himalaya CLI (github.com/pimalaya/himalaya), its OAuth helper ortie (github.com/pimalaya/ortie) and Proton Mail Bridge (proton.me/mail/bridge) reach the Ubuntu hosts, where none of the three is in the Ubuntu or Debian archives?
**Options considered:** himalaya and ortie from the GitHub release tarball into `~/.local/bin` / upstream's `install.sh` with `PREFIX=~/.local` / `cargo install`; Bridge from the amd64 .deb on its GitHub release / the .deb from proton.me's download page / skipped on Linux; a gate for the company host dev-server-frank / none
**Chosen:** One `email` role on both hosts, no gate. himalaya and ortie come from their release tarballs through `tasks/pimalaya.yml`, a parametrised copy of the purelymail role (Q27): resolve the tag from the releases/latest redirect, unpack the one binary, converge on the first line of `--version`. Bridge comes from the `.deb` on the ProtonMail/proton-bridge GitHub release, gated on `dpkg-query`'s version and on `uname -m` being `x86_64`, because Proton ships amd64 only; the .deb's `.sig` is not verified, which the task's `shortcut:` comment records. Accounts are configured by hand.
**Decided-by:** human
**Justification:** Frank picked the tarball over `install.sh` (which re-downloads every run, so it would need the same version probe) and over cargo (minutes of compile per release, rejected for purelymail in Q27), and chose no gate for dev-server-frank, on 2026-10-12. Both Ubuntu hosts are x86_64.
**Outcome:** applied
**Ref:** macbook-provision Q223, omarchy-provision Q16

## Q29 — interactive/whats-next-audit — gate-resolution

**Question:** The port's eight `assumed` calls, Q16 to Q23 (startup-line placement, the bash omarchy role, the `shell`/`omarchy` role names, codex via npm, agent-sync's release lookup, paseo's systemd user unit, keeping upstream's DECISIONS citations, four small group-A calls), were listed to Frank on 2026-10-12. Ratify them?
**Options considered:** ratify all eight / revisit any / leave them assumed
**Chosen:** Ratified all eight as applied, in one batch.
**Decided-by:** human
**Justification:** Every one has been running in the nightly sweep on both hosts since the port; none was questioned.
**Outcome:** applied
**Ref:** (this commit); macbook-provision Q224
**Supersedes:** Q16, Q17, Q18, Q19, Q20, Q21, Q22, Q23 — assumed calls ratified by the user

## Q30 — interactive/omp-update-rate-limit — deviation

**Question:** Upstream macbook-provision Q225 gives `omp update` `failed_when: false` and a warning task, after an unauthenticated GitHub API rate limit aborted a whole play at that task on 2026-10-12. Port it?
**Options considered:** port it / leave the task failing here
**Chosen:** Ported as is. The two Ubuntu hosts carry a GitHub token today, but the same per-IP budget is shared with every other tool, so the failure is possible here too.
**Decided-by:** human (upstream, 2026-10-12); agent (the port)
**Justification:** One tool's update check must not skip every role after it; the mise role here already handles the same failure this way.
**Outcome:** applied
**Ref:** (this commit); macbook-provision Q225

## Q31 — interactive/npm-global-stale-shim — bugfix

**Question:** Upstream macbook-provision Q227 fixes the shared `npm_global` probe after dev-server-frank's openclaw and gemini were stranded under node 24.17.0 with a stale mise shim that made the role skip the install. Port it?
**Options considered:** port it / fix the two hosts by hand
**Chosen:** Ported as is; the file is identical in both repos. dev-server-frank is repaired by rerunning its openclaw and gemini roles.
**Decided-by:** agent
**Justification:** The bug was found on this repo's host and the file is shared verbatim with upstream.
**Outcome:** applied
**Ref:** (this commit); macbook-provision Q227

## Q32 — interactive/lcu-role — scope

**Question:** Upstream macbook-provision Q228 adds an `lcu` role (Local Computer Use, amontlabs/lcu). Port it?
**Options considered:** a role gated on `/usr/lib/chatgpt` that skips today / also install the ChatGPT .deb / no role
**Chosen:** No role. supermicro and dev-server-frank have no ChatGPT desktop app and no X11 desktop session (`XDG_SESSION_TYPE=tty`), and LCU needs both. Should a desktop host appear, the Linux path is `/opt/lcu` through `sudo ./scripts/install.sh --user "$(id -un)" --runtime-only`, then `lcu setup --agent <x> --session direct --yes` from inside the desktop session. AGENTS.md lists the omission.
**Decided-by:** human
**Justification:** Frank chose "skip the Linux roles" on 2026-10-12 when the prerequisites were laid out; a role that always skips is dead code.
**Outcome:** applied
**Ref:** (this commit); macbook-provision Q228

## Q33 — interactive/removemacai — scope

**Question:** Upstream macbook-provision Q229 adds a `removemacai` role (RemoveMacAI's CLI, its configuration profile and per-user tweaks). Port it?
**Options considered:** port it / no role
**Chosen:** No role. RemoveMacAI changes macOS settings only: Apple Intelligence, a macOS configuration profile, and Finder, Dock and macOS defaults. Linux has none of them. AGENTS.md and README list the omission, and the upstream sync point moves to fdb74fc.
**Decided-by:** agent
**Justification:** Precedent macbook-provision Q222 (`1password`): a macOS-only role is not ported, and the sibling repos list it among the roles they leave out.
**Outcome:** applied
**Ref:** (this commit); macbook-provision Q229

## Q34 — interactive/browseros-neo — gate-resolution

**Question:** Upstream macbook-provision Q237 adds `browseros-neo`. Frank wants it on supermicro, not on every Ubuntu host. Upstream's docs say neo has no Linux build yet. How is it installed, and on which hosts?
**Options considered:** the CDN's undocumented `.deb` / its AppImage / no Linux role; gate by hostname / by the presence of a desktop session / no gate
**Chosen:** apt installs `https://cdn.browseros.com/download/BrowserOS_neo.deb` (package `browserclaw`) on each run, and only on the hostnames in `browseros_neo_hosts`, which holds supermicro alone. The MCP entry and skill steps are upstream's.
**Decided-by:** human (the hosts: Frank, 2026-10-12); agent (the package and the gate)
**Justification:** The CDN alias returns the 0.51.0 build (182 MB). Its postinst adds no apt repo and only registers `x-www-browser` alternatives, so the deb URL is the only upgrade path. The apt module's version compare keeps `changed` honest. dev-server-frank is headless (no xsessions) and a company host. A hostname list states Frank's ask directly. The hostname comes from `hostname -s` because single-role runs gather no facts.
**Outcome:** applied
**Ref:** (this commit); macbook-provision Q237

## Q35 — interactive/browseros-neo — deviation

**Question:** Upstream macbook-provision Q240 registers neo's MCP server in every agent and corrects two parts of upstream Q237: the port and the skill refresh. Port it?
**Options considered:** port it as is / keep Q237's shape
**Chosen:** Ported as is: URL `http://127.0.0.1:9010/mcp`; the same `mcp add` and JSON-merge tables; an entry with another URL is replaced; the skill installs only when missing. This repo's install steps are unchanged.
**Decided-by:** human (the other agents: Frank, 2026-10-12); agent (the port)
**Justification:** The Linux build is the same Chromium with the same `kDefaultProxyPort = 9010` patch, so the port fix applies here too. The agents and their config paths are the same as on macOS.
**Outcome:** applied
**Ref:** (this commit); macbook-provision Q240, ubuntu-provision Q34
**Supersedes:** ubuntu-provision Q34 — its MCP port 9200 and its skill refresh on every play

## Q36 — interactive/bitwarden — gate-resolution

**Question:** Upstream macbook-provision Q242 adds a `bitwarden` role: the Electron app, `bw` and `rbw`. Frank wants the app skipped on headless Linux hosts. Where does each client come from here, and what counts as headless?
**Options considered:** for the app: the official `.deb` / snap / Flathub (community build); for `bw`: npm `@bitwarden/cli` / the release zip; for `rbw`: apt / cargo; for the gate: a hostname list like Q34 / a desktop session file
**Chosen:** apt `rbw`; npm `@bitwarden/cli` through `nodejs/npm_global`; the official `.deb`, whose version comes from the redirect of Bitwarden's download link and is compared with `dpkg-query`. The app installs only when `/usr/share/xsessions` or `/usr/share/wayland-sessions` holds a `*.desktop` file. The upstream sync sha stays at fdb74fc, as it did for Q34 and Q35, because upstream's ego-browser commits are still not ported.
**Decided-by:** human (the headless rule: Frank, 2026-10-12); agent (the sources)
**Justification:** Ubuntu 26.04 universe ships rbw 1.15.0, the same version as Homebrew. npm is how this repo installs other Node CLIs. The `.deb` is Bitwarden's own build; the redirect names the version with no GitHub API call (the Proton Bridge pattern in roles/email). Frank stated the rule as "headless", and Q34 already describes dev-server-frank as headless because it has no xsessions, so the session-file test states the rule directly and needs no list to maintain.
**Outcome:** applied
**Ref:** (this commit); macbook-provision Q242

## Q37 — interactive/bitwarden — deviation

**Question:** Q36 says Ubuntu 26.04 ships rbw 1.15.0, the same version as Homebrew. The first run on supermicro and dev-server-frank installed 1.13.2-7. Keep apt?
**Options considered:** keep apt `rbw` 1.13.2 / the `.deb` on doy/rbw's GitHub release / `cargo install rbw`
**Chosen:** Keep apt. `apt` role upgrades bring a newer rbw when the archive gets one.
**Decided-by:** agent
**Justification:** 1.15.0 is in a newer Ubuntu series, not in resolute. 1.13.2 talks to Vaultwarden the same way, and the apt package keeps rbw on the repo's normal upgrade path with no second channel.
**Outcome:** applied
**Ref:** (this commit)
**Supersedes:** Q36 — only its claim that resolute ships rbw 1.15.0

## Q38 — interactive/macos-connectors — scope

**Question:** Upstream macbook-provision Q236 adds a `macos-connectors` role: CLIs for Reminders, Messages, Notes and the other Apple apps. Port it?
**Options considered:** port it / no role
**Chosen:** No role. AGENTS.md and README list the omission.
**Decided-by:** agent
**Justification:** Each CLI drives a macOS app that Linux does not have. Precedent Q33 (`removemacai`): a macOS-only role is not ported and is listed with the omitted roles.
**Outcome:** applied
**Ref:** (this commit); macbook-provision Q236

## Q39 — interactive/ego-browser — scope

**Question:** Upstream macbook-provision Q239 and Q241 add an `ego-browser` role: the `ego-browser` skill, Ego Lite through the skill's `install.sh`, an onboarding check and a nightly upgrade. Port it?
**Options considered:** port it for supermicro, as Q34 did for BrowserOS neo / no role
**Chosen:** No role, and no `citrolabs/ego-lite` entry in the skills role. AGENTS.md and README list the omission. The upstream sync point moves to 5b2ec85. The other commits since fdb74fc need no port here: lcu (Q229, Q230, Q233, Q234) and removemacai (Q235) are omitted roles, fec7f1c is a cask `--adopt` fix, Q231, Q232 and Q238 change only upstream's journal, and Q237, Q240 and Q242 are ported as Q34, Q35 and Q36.
**Decided-by:** agent
**Justification:** Ego Lite ships no Linux build. The skill's `scripts/install.sh` downloads only `cdn.ego.app/setup/macos/{arm64,x64}` DMGs, and lite.ego.app offers only macOS and Windows (checked 2026-10-12). Without the app, the skill has nothing to drive. Revisit when a Linux build appears.
**Outcome:** applied
**Ref:** (this commit); macbook-provision Q239, Q241

## Q40 — interactive/orca — gate-resolution

**Question:** Upstream macbook-provision Q243 adds an `orca` role: the desktop app on MacBooks, plus the server from upstream's `orca serve service install` on always-on Macs. Where does Orca come from on Ubuntu, and which hosts run the server?
**Options considered:** the `.deb` / the AppImage from the GitHub release; the server on every host / only on headless hosts
**Chosen:** The `.deb` (`orca-ide_<tag>_<arch>.deb`), versioned from the `releases/latest` redirect, on every host, with the server on every host through `orca-ide serve service install --port 6768` and lingering enabled. As upstream does, the role skips the server with a message while the installed Orca predates `serve service`. The upstream sync point moves to 734e118. 81b7b61 (OpenSWE/lessons) was ported already.
**Decided-by:** human (the server on always-on hosts, and waiting for the upstream installer: Frank, 2026-10-12); agent (the `.deb`)
**Justification:** Every host here is a server (Q9), so the always-on gate is always true. Orca ships no apt repo. The `.deb`'s post-install script links `/usr/bin/orca-ide`, a stable path that the service unit can pin. An AppImage would need its own link and FUSE. The redirect gives the tag without a GitHub API call, as in roles/email.
**Outcome:** applied
**Ref:** (this commit); macbook-provision Q243

## Q41 — interactive/bitwarden — deviation

**Question:** Upstream macbook-provision Q244 has the `bitwarden` role point `bw` and `rbw` at Vaultwarden, except on archs-mac-mini. Port it?
**Options considered:** port it as is / keep install-only
**Chosen:** Ported: the same `tasks/config.yml` (read, write only when different, report a `bw` that is logged in to another server) and the same URL and email vars. No host gate: archs-mac-mini, the one host with its own Vaultwarden, is a Mac.
**Decided-by:** human (configure every host except archs-mac-mini: Frank, 2026-10-12); agent (the port)
**Justification:** `bw config server` and `rbw config` behave the same on Linux. Frank already had both set by hand on this repo's hosts, so the role keeps that across a rebuild.
**Outcome:** applied
**Ref:** (this commit); macbook-provision Q244
**Supersedes:** Q36 — only its "install only" part

## Q42 — interactive/1password — deviation

**Question:** Frank asked for the `1password` role here too (upstream Q245 drops its `~/personal-agent` gate): the desktop app, the `op` CLI and the Claude Code plugin. How does it port to apt?
**Options considered:** the documented `.list` repo setup / the exact files the package's postinst writes; app on every host / app only with a desktop session
**Chosen:** The role writes `/usr/share/keyrings/1password-archive-keyring.gpg` and `/etc/apt/sources.list.d/1password.sources` with the same bytes as the `1password` package's postinst, then apt-installs `1password-cli`, and `1password` only when a desktop session exists (the Q36 probe). The plugin steps are upstream's, unchanged. No debsig policy: Ubuntu does not run debsig-verify by default, and the app's postinst adds the policy where the app is installed.
**Decided-by:** human (every host, plugin too, skip the app when headless: Frank, 2026-10-13); agent (the repo files)
**Justification:** The postinst rewrites the `.sources` file and keyring on every upgrade, and comments out a `1password.list`, so any other path or content would flip back and forth between the package and the role. dev-server-frank has no session file, so it gets the CLI and plugin only.
**Outcome:** applied
**Ref:** (this commit); macbook-provision Q220, Q245
**Supersedes:** the "omits 1password (upstream Q222)" line in AGENTS.md

## Q43 — interactive/herdr-ui — deviation

**Question:** Frank asked for Herdr UI (`curl -fsSL https://herdrui.dev/install.sh | sh`) on the Linux hosts. Does the herdr role install it on a headless host too?
**Options considered:** every host / only a host with a desktop session
**Chosen:** Only a host with an X11 or Wayland session file (the Q36 probe), so supermicro gets it and dev-server-frank does not; the role says so in a debug message. A `creates: /usr/bin/herdr-gpui` guard keeps it to one install, and updates come from the app's own App Updates panel.
**Decided-by:** agent
**Justification:** Herdr UI is a GUI client, and its package pulls in X11, Wayland and Vulkan libraries that a host without a display cannot use. Q42 settled the same case for the 1Password app the same way.
**Outcome:** assumed
**Ref:** (pending); macbook-provision herdr role (`penso/tap/herdr-gpui` cask)

## Q44 — interactive/herdr-ui — deviation

**Question:** Keep Herdr UI in the herdr role?
**Options considered:** keep it / remove it
**Chosen:** Removed, on every host. 39ea1d1 is reverted, here and in the other two repos.
**Decided-by:** human (Frank, 2026-10-16: Herdr UI is not needed)
**Justification:** Frank does not need the GUI client, so the headless question in Q43 is moot.
**Outcome:** applied
**Ref:** (this commit)
**Supersedes:** Q43 — Herdr UI is not installed at all

## Q45 — interactive/1password-token — deviation

**Question:** Port upstream 08751d9, which documents OP_SERVICE_ACCOUNT_TOKEN in .env.example and the 1password role?
**Options considered:** port it / skip it
**Chosen:** Skipped. b71065e is reverted, and the token stays out of this repo's .env.example and 1password role.
**Decided-by:** human (Frank, 2026-10-16: only the control-plane hosts need headless `op`)
**Justification:** Only mac-mini-m6, mac-mini-m2 and macbook-air get a 1Password service account (~/.agents/docs/1password.md), and all three are Macs. No host this repo provisions gets one.
**Outcome:** applied
**Ref:** (this commit); macbook-provision 08751d9

## Q46 — interactive/open-pstack-removal — deviation

**Question:** Port macbook-provision Q247, which removes open-pstack from every host through retire tasks in the claude-code and codex roles?
**Options considered:** port it / skip it
**Chosen:** Ported unchanged: the claude-code role uninstalls `pstack@open-pstack` and removes the `open-pstack` marketplace where present; the codex role removes the plugin, the marketplace and its hook-trust entry. The install steps are gone.
**Decided-by:** human
**Justification:** open-pstack is on every host, Linux ones included, and the user wants it gone everywhere. Delete the retire tasks once every host is clean.
**Outcome:** applied
**Ref:** (this commit); macbook-provision Q247

## Q47 — interactive/context-mode — gate-resolution

**Question:** Port the macOS context-mode role, and with which agents?
**Options considered:** port it / skip it
**Chosen:** Ported. The agents and installers are the same as on macOS: Claude Code, Codex, OpenCode, pi, oh-my-pi, Gemini CLI, Copilot CLI, kimi-code and OpenClaw. Hermes, Crush and Grok are skipped. The OpenClaw half has no always-on gate, because every Ubuntu host is always-on, but it still waits for OpenClaw's onboarding.
**Decided-by:** human
**Justification:** The user asked for context-mode in all three provision repos, each agent through its own installer. The reasons for the per-agent calls are in macbook-provision Q248–Q251.
**Outcome:** applied
**Ref:** (this commit); macbook-provision Q248–Q251

## Q48 — interactive/context-mode — tradeoff

**Question:** Should OpenClaw's capability consent for context-mode be given on install and on update?
**Options considered:** install and update / install only / neither
**Chosen:** Install only. A consent refusal on update is tolerated and reported, and the plugin keeps its version.
**Decided-by:** agent
**Justification:** Same call as macbook-provision Q252. On this repo's hosts OpenClaw 2026.10.5 refused the install without `--accept-capabilities` (dev-server-frank, 2026-10-18).
**Outcome:** applied
**Ref:** (this commit); macbook-provision Q252

## Q49 — interactive/context-mode — irreversible-action

**Question:** Trust context-mode's six Codex hooks on this repo's hosts?
**Options considered:** leave it to the per-host `/hooks` step / trust them headlessly
**Chosen:** Trusted headlessly on dev-server-frank (plugin installed), and ahead of time on supermicro. grok-bot did not answer ssh and was skipped.
**Decided-by:** agent
**Justification:** The user asked for it. Same review, method and revert path as macbook-provision Q253; dev-server-frank's hashes matched mac-mini-m6's.
**Outcome:** applied
**Ref:** (this commit); macbook-provision Q253

## Q50 — interactive/grokbot-box — scope-change

**Question:** grokbot-box, the rebuilt grok-bot, runs Debian 13 (trixie), not Ubuntu. Provision it with this repo?
**Options considered:** patch the Ubuntu-only apt URLs, then bootstrap / install only Claude Code and pstack / stop and rebuild on Ubuntu
**Chosen:** Patch, then bootstrap. The Docker and Tailscale apt URLs take the distro from `ansible_facts['distribution'] | lower`, which is still `ubuntu` on supermicro and dev-server-frank. Other Debian gaps get fixed as the first run finds them.
**Decided-by:** human
**Justification:** Both vendors publish a `debian/trixie` repo (checked 2026-10-19, HTTP 200). With the Ubuntu URL, Docker's source would 404 and break every later `apt update` on the host.
**Outcome:** applied
**Ref:** (this commit)

## Q51 — interactive/grokbot-box — deviation

**Question:** On Debian, Ansible stops with "could not initialize the preferred locale", because ssh forwards `LANG=en_US.UTF-8` and the image has no such locale. Where should the fix go?
**Options considered:** generate en_US.UTF-8 in `bootstrap.sh` / force `LC_ALL=C.UTF-8` in each ssh command / stop forwarding LANG from the Macs
**Chosen:** `bootstrap.sh` installs `locales` and generates en_US.UTF-8 when `locale -a` lacks it. It skips that step on Ubuntu, where the locale is already present.
**Decided-by:** agent
**Justification:** It fixes the host once, so the nightly sweep's ssh command stays the same for every host. Measured on grokbot-box 2026-10-19: `locale -a` listed only C, C.utf8 and POSIX.
**Outcome:** applied
**Ref:** (this commit)

## Q52 — interactive/grokbot-box — deviation

**Question:** grokbot-box is a container whose PID 1 is `tini`, not systemd, so the paseo role stopped at `loginctl enable-linger`. orca and tailscale need systemd too. How should the play handle it?
**Options considered:** skip the three roles when `service_mgr` is not systemd / guard each systemd task inside the roles / run the daemons another way (supervisor, a bashrc launcher)
**Chosen:** `main.yml` skips paseo, orca and tailscale when `ansible_facts['service_mgr'] != 'systemd'`. Every systemd host still runs them unchanged.
**Decided-by:** agent
**Justification:** All three roles exist to run a systemd daemon, so guarding task by task would leave half-configured roles. tailscaled already runs on the box in userspace mode, started outside Ansible (checked 2026-10-19). Paseo and Orca servers there are not needed for the gateway work; run them another way only if Frank wants them.
**Outcome:** applied
**Ref:** (this commit)

## Q53 — interactive/grokbot-box — deviation

**Question:** Debian 13 has no `rbw` package, so the bitwarden role failed. How should it get `rbw`?
**Options considered:** build it with cargo on Debian / skip bitwarden on Debian / download a release binary
**Chosen:** On Debian, install `pinentry-curses`, `cargo install rbw`, and link it to `/usr/local/bin/rbw`, where the config tasks expect it. Ubuntu keeps the apt package.
**Decided-by:** agent
**Justification:** cargo is already on the host from the rust role, and the build needs no new trust root. The rest of the role stays the same on both distros.
**Outcome:** applied
**Ref:** 101b246

## Q54 — interactive/grokbot-box — deviation

**Question:** On grokbot-box, Playwright's `install-deps` failed in 2 of 4 full runs because deb.debian.org returned HTTP 500 to its `apt-get update`. Twelve test requests a few minutes later all returned 200. How should the play handle a mirror error that comes and goes?
**Options considered:** retry the task / switch the host to another mirror / rerun the play by hand
**Chosen:** The task retries up to 3 times, 30 s apart.
**Decided-by:** agent
**Justification:** The error is on the mirror's side and short, so a retry fixes it on every host without changing any host's apt sources. A mirror change touches the host's config and needs Frank.
**Outcome:** applied
**Ref:** (this commit)

## Q55 — interactive/pi-default-deepseek — deviation

**Question:** Pi's new default is deepseek-v4.1-flash at thinking level high, but the gateway catalog marks that model non-reasoning, so Pi would ignore "high". Which side should change, and how far should the change reach?
**Options considered:** flip the model to reasoning in Pi's payload / keep it non-reasoning, so "high" applies only to reasoning models; change the three provision repos only / also change the m2 gateway scripts
**Chosen:** In `roles/pi/files/agent`, `defaultModel: cliproxy/deepseek-v4.1-flash` and `defaultThinkingLevel: high`, and the deepseek-v4.1-flash entry gets `reasoning: true`. Only the three provision repos change.
**Decided-by:** human
**Justification:** Frank chose both. A test request through the gateway (Anthropic messages API, thinking enabled) returned a thinking block from deepseek-v4.1-flash, so the flag was wrong. Known conflict: macbook-provision `gateway/cliproxy-assert-pi` still re-asserts `cliproxy/claude-opus-5-5` and `reasoning: false` every hour, and `cliproxy-tier-host.py` reports pi as `DEFAULT=…`. Until those scripts change, the playbook and the hourly job undo each other's change on each host.
**Outcome:** applied
**Ref:** (pending)

## Q56 — interactive/pi-default-deepseek — deviation

**Question:** Pi 1.3.0 ignored `defaultModel: "cliproxy/<id>"` and fell back to the first provider with a key (`anthropic/claude-opus-4-8`). How should the payload name the default?
**Options considered:** keep the combined `provider/id` string / split it into `defaultProvider` + `defaultModel`
**Chosen:** `"defaultProvider": "cliproxy"` and `"defaultModel": "deepseek-v4.1-flash"`.
**Decided-by:** agent
**Justification:** Pi's `dist/core/model-resolver.js` (step 2, "saved default") uses the saved default only when both `defaultProvider` and `defaultModel` are set, and it looks the model up by bare id. A `pi -p --mode json` run afterwards answered from `cliproxy`/`deepseek-v4.1-flash`, with a thinking block. So the earlier `cliproxy/claude-opus-5-5` value probably never took effect either. `cliproxy-assert-pi` and `cliproxy-tier-host.py` still write and check the combined form, so the hourly re-assert would set an id Pi cannot resolve.
**Outcome:** applied
**Ref:** (pending)

## Q57 — interactive/hindsight-role — tradeoff

**Question:** Port macbook-provision's `hindsight` role (agent CLIs wired to the fleet Hindsight server on mac-mini-m2) and its pi-role change here?
**Options considered:** same role, same files / a Linux-specific variant
**Chosen:** The same files. The role branches only for the relay (a LaunchAgent on macOS, a systemd user unit on Linux), so one copy serves all three repos. The pi role keeps the Hindsight `extensions` entry, as in macbook-provision.
**Decided-by:** agent
**Justification:** Fleet rule: a change in one provisioning repo is synced to the other two. The reasoning is in macbook-provision Q284 and coding-agent Q605–Q610.
**Outcome:** applied
**Ref:** macbook-provision 631f64a

## Q58 — interactive/orca-remote-servers — tradeoff

**Question:** Port macbook-provision Q289 (the Orca service advertises the host's Tailscale IPv4) here?
**Options considered:** same change / skip
**Chosen:** The same change: the install task adds `--pairing-address <tailscale ip -4>` when it reads a `100.x.y.z` address, and the README lists the manual pairing steps. macbook-provision's `/usr/local/bin/orca` fix does not apply, because Linux has no such link.
**Decided-by:** agent
**Justification:** Fleet rule: a change in one provisioning repo is synced to the other two. The reasoning is in macbook-provision Q289.
**Outcome:** applied
**Ref:** 437b650, macbook-provision 92a6870

## Q59 — interactive/orca-cli-registration — gate-resolution

**Question:** Frank asked to register the Orca CLI under Settings → General → Orca CLI on every host. What does registering mean on Linux, and how does the role do it?
**Options considered:** a role-owned symlink matching the app's check / clicking Register in each app by hand / a symlink with `force`
**Chosen:** An `ansible.builtin.file` link from `~/.local/bin/orca-ide` to `/opt/Orca/resources/bin/orca-ide`, without `force`.
**Decided-by:** agent
**Justification:** In Orca 1.4.239's CLI installer (app.asar), Linux counts the CLI as registered when `~/.local/bin/orca-ide` resolves to the app's `resources/bin/orca-ide`, and the app checks nothing else. Without `force`, a file there that is not a link fails the task, as the app also refuses to replace a non-Orca command. supermicro already had that link, made by hand on 2026-10-17, so the role now keeps it and gives it to new hosts. On macOS the cask's link already counts: Frank saw Registered on macbook-pro-m3, so macbook-provision changed only its README.
**Outcome:** applied
**Ref:** 92c7c3a

## Q60 — interactive/orca-cli-skill — tradeoff

**Question:** Port macbook-provision Q290 (the orca role installs Orca's `orca-cli` skill with Orca's own installer) here?
**Options considered:** same tasks / skip
**Chosen:** The same four tasks, with `bash -lc` and this repo's CLI path.
**Decided-by:** agent
**Justification:** Fleet rule: a change in one provisioning repo is synced to the other two. The reasoning is in macbook-provision Q290.
**Outcome:** applied
**Ref:** c8b5244, macbook-provision f1b98d1

## Q61 — interactive/orca-server-only — deviation

**Question:** On mac-mini-2018-omarchy the desktop app failed with "Another orcad … already owns the data root /home/frank/.config/orca", because the `orca-serve` service holds the profile. How should Linux hosts run Orca?
**Options considered:** the app as a client of the local server, on its own profile / the app as the server, with no service / the server alone, and the launcher hidden / the server alone, with the package swapped for an extracted AppImage
**Chosen:** The server alone. The package stays, and the role writes `~/.local/share/applications/orca-ide.desktop` with `Hidden=true` and `NoDisplay=true`, so the launcher no longer lists Orca. The service, the CLI link and the `orca-cli` skill are unchanged.
**Decided-by:** human
**Justification:** Frank asked for the CLI alone on Linux, with `orca serve` as the remote server and no desktop app. Orca ships no CLI-only build: `resources/bin/orca-ide` is a script that runs the app's Electron binary, and `orca serve` needs the same files, so Frank chose to keep the package and hide its launcher rather than replace it. A user entry with the same name overrides the system one and survives package upgrades. macOS is unchanged: there the desktop app and the service share the profile, and the supervisor waits while the app serves.
**Outcome:** applied
**Ref:** ec3791c

## Q62 — interactive/cliproxy-relay — deviation

**Question:** The remote hosts now reach the CLIProxyAPI gateway by the fleet rule (LAN > Tailscale > reverse SSH tunnel, coding-agent `devops/service-access.md`, Q632 there). Where does the gateway's local relay come from?
**Options considered:** a new role with its own relay copy / the hindsight role's relay tasks looped over a per-service list
**Chosen:** The hindsight role's relay tasks loop over `hindsight_relays` (hindsight 8888 → 18888, cliproxy 8317 → 18317). One binary, `~/.local/bin/hindsight-relay`, installed once in `client.yml`; `relay.yml` and the two templates take the service from the loop var `relay`. Unit names `me.soulmachine.<name>-relay` / `<name>-relay.service`, so the Hindsight units keep their labels.
**Decided-by:** agent
**Justification:** The same tasks, templates and binary already exist in all three provision repos; a list is the smallest change, and a second copy of the relay script would drift. The remote hosts are exactly the hosts the role already gives a relay. Same change in macbook-, ubuntu- and omarchy-provision.
**Outcome:** applied
**Ref:** (pending)

## Q63 — interactive/openclaw-missing-node — gate-resolution

**Question:** macbook-provision Q292 removes Homebrew's `node`, and its `openclaw` role now rewrites the daemon when the daemon's Node is gone, wherever that Node sits in the service's arguments. This repo has the same stale-daemon check. Port it?
**Options considered:** port the check / leave it, since this host family keeps its system or mise Node
**Chosen:** Ported: the check finds the first argument ending in `/node` (falling back to the first argument), and a daemon whose Node no longer exists counts as stale, as does a mise Node that differs from the current one or a version mismatch.
**Decided-by:** agent
**Justification:** The provisioning repos stay in sync (`~/.agents/AGENTS.md`), and a Node pruned by mise or a package upgrade leaves the daemon with nothing to run here too. Same change in macbook-, ubuntu- and omarchy-provision.
**Outcome:** applied
**Ref:** macbook-provision Q292

## Q64 — interactive/tailscale-early-return — deviation

**Question:** macbook-provision Q295 ends the tailscale role at once when `tailscale status --json` reports `BackendState: Running`. Port it?
**Options considered:** port the early return / keep running the install and key-expiry steps on every play
**Chosen:** Ported: the first task probes `tailscale status --json`, and rc 0 with `Running` runs `meta: end_role`, which skips the apt repo and package and the service, `tailscale up` and key-expiry. The enrolment block's own probe and its two `Running` conditions are gone.
**Decided-by:** human
**Justification:** The user asked for the early return, and the provisioning repos stay in sync (`~/.agents/AGENTS.md`). The cost is the same as on the Macs: key-expiry now runs only on a run that starts offline, in practice the enrolment run. Linted only; this change has not run on a Linux host.
**Outcome:** applied
**Ref:** macbook-provision Q295

## Q65 — interactive/npm12-allow-scripts — tradeoff

**Question:** npm 12 stops running dependency install scripts unless allowed. Which npm globals should these hosts allow?
**Options considered:** follow macbook-provision Q303 (`opencode-ai`, `@inulute/cux`) / test on Ubuntu first
**Chosen:** Follow Q303: the nodejs role writes `allow-scripts=opencode-ai,@inulute/cux` to `~/.npmrc`.
**Decided-by:** agent
**Justification:** This repo installs both packages the same way the Macs do (npm globals from the opencode and claude-extras roles). Both postinstall scripts pick the binary by platform and arch with the same code on every OS, so the macOS measurement in Q303 carries over. No Ubuntu host was tested.
**Outcome:** assumed
**Ref:** roles/nodejs/tasks/main.yml (this commit); macbook-provision Q303

## Q66 — interactive/npm12-allow-scripts — gate-resolution

**Question:** Does Q65's assumption hold on Ubuntu, that `opencode-ai` and `@inulute/cux` need `allow-scripts` under npm 12?
**Options considered:** keep `allow-scripts=opencode-ai,@inulute/cux` / change the list
**Chosen:** Keep it. Same answer as Q65, now measured.
**Decided-by:** agent
**Justification:** Tested on supermicro (x86_64, Node 24.22.2) on 2026-10-29 with `npx npm@12.2.1 install -g` into a throwaway prefix. With an empty user config, `opencode` and `cux` both failed on `--version`. With the `allow-scripts` line, they ran (`1.19.5`, `cux 0.4.1`).
**Outcome:** applied
**Ref:** roles/nodejs/tasks/main.yml (4ee5ddc)
**Supersedes:** Q65 — moves its outcome from assumed to measured

## Q67 — interactive/npm12-allow-scripts — deviation

**Question:** Does grok, which ran in Q66's test, also need its install script under npm 12?
**Options considered:** keep Q66's list / add `@xai-official/grok`
**Chosen:** Add it: `allow-scripts=opencode-ai,@inulute/cux,@xai-official/grok`.
**Decided-by:** agent
**Justification:** Only grok's postinstall moves `~/.grok/bin/grok` to a new version, and the launcher runs that file whenever it exists, so without the script an upgrade keeps the old binary. Measured on macOS and on Omarchy (macbook-provision Q305, omarchy-provision Q50). This repo installs grok the same way, as an npm global, so the same applies. Not run on an Ubuntu host.
**Outcome:** applied
**Ref:** roles/nodejs/tasks/main.yml (this commit); macbook-provision Q305
**Supersedes:** Q66 — adds grok to the list

## Q68 — interactive/node-lts-jump-globals — deviation

**Question:** When Node LTS moved to a new major (24.22.2 → 26.13.0, 2026-10-30), the "Reinstall the npm globals" step skipped and `cf` failed with "No version is set" on mac-mini-m6 and supermicro. How should the role list the old globals so the reinstall runs?
**Options considered:** pin `node@24.22.2` globally (the error's own hint) / install CLIs through mise's `npm:` backend / list the globals through `mise exec` on the newest installed Node instead of the bare `npm` shim
**Chosen:** List the globals with `mise exec node@<newest installed> -- npm ls -g`, the newest installed version taken from `mise ls node --installed --json`; skip the probe when no Node is installed.
**Decided-by:** agent
**Justification:** The probe ran `npm` through the shim. Once a new LTS ships, mise resolves `lts` to it before it is installed, so the shim fails, `failed_when: false` hides it, the list is empty and the reinstall skips. Pinning goes against macbook-provision Q15 (stay on node@lts) and the role rewrites it to `lts` the next night. Moving every role to the `npm:` backend is a much larger change. Tested: with only 24.x installed the probe lists cf, defuddle, muse-bot, rea-agents and agent-browser; with none installed it skips. Known limit: a newer non-LTS Node installed beside the LTS would be read instead. The lost globals on m6 and supermicro were reinstalled by hand the same day.
**Outcome:** applied
**Ref:** (pending)

## Q69 — interactive/github-two-accounts — gate-resolution

**Question:** macbook-provision grew optional secondary-GitHub-account wiring in its github role (its Q309, commits 049c2b4 and c2e5a9f, 2026-10-31). Port it now or wait for the next full upstream catch-up?
**Options considered:** wait for the catch-up from the Upstream sha / port the two commits now
**Chosen:** Ported now, verbatim except the journal references in secondary.yml now name macbook-provision explicitly: `roles/github/tasks/secondary.yml`, its include in `tasks/main.yml` (gated on `GITHUB_SECONDARY_EMAIL`), and the `GITHUB_SECONDARY_*` block in `.env.example`. The Upstream sha in AGENTS.md stays where it is; skip these two commits when the next catch-up walks the upstream log.
**Decided-by:** human
**Justification:** Frank asked for the sync in-session (2026-10-31). No Ubuntu host sets the variables yet, so the role's behavior is unchanged everywhere (the include skips); the wiring is OS-agnostic (git config, blockinfile, lineinfile on $HOME paths) and the dotenv role dequotes values the same way as upstream's. Not runnable on the Mac that authored it: verified by ansible syntax check only, so the first Ubuntu host to set GITHUB_SECONDARY_* should run the github role standalone first.
**Outcome:** applied
**Ref:** (pending); macbook-provision Q307–Q309

## Q70 — interactive/lcu-to-agent-desktop — tradeoff

**Question:** macbook-provision Q310 retired lcu and added agent-desktop as an npm global in all three repos. These hosts have no graphical session, so agent-desktop cannot drive apps here. Install it anyway?
**Options considered:** install it like the Macs / leave the role out until a host has a desktop
**Chosen:** Install it, through the same nodejs `npm_global` include as the Macs, with `agent-desktop` on the `~/.npmrc` `allow-scripts` line. lcu leaves the list of omitted upstream roles in AGENTS.md, since upstream no longer has it.
**Decided-by:** human
**Justification:** Frank asked for agent-desktop on all three repos. The package ships Linux x64 and arm64 binaries; it needs a session with at-spi2-core to act, which the role comment and README say.
**Outcome:** applied
**Ref:** (pending)

## Q71 — interactive/retire-context-mode — hard-to-undo

**Question:** Code mode (`CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=1`, now in the claude-code role's `env` map) replaces context-mode. Should the context-mode role only be dropped, or should it also uninstall context-mode from every agent?
**Options considered:** drop the role and leave the installs in place / turn it into a removal role that uninstalls from every agent, then drop it
**Chosen:** a removal role, in all three provision repos. It uninstalls the Claude Code and Codex plugins and marketplaces, the OpenCode plugin entry, the Copilot CLI and kimi-code MCP servers, the Copilot hooks and `/ctx-*` skills, the pi and oh-my-pi packages, the OpenClaw plugin and the global CLI, then fails if anything is left. The pi role and the codex retrust list no longer name context-mode. Delete the role once every host passes.
**Decided-by:** human (uninstall everywhere, all three repos); agent (the extent below)
**Justification:** The user chose this when asked. The agent added two steps after the first run on m2 left things behind. It deletes the Claude Code and Codex plugin caches, because the uninstallers keep every old version (200 MB on m2). It also runs `npm uninstall -g` in every mise Node install, because a Node upgrade leaves npm globals on the old Node (24.22.2 and 26.13.0 on m2 still had context-mode, so its shim kept resolving). This follows the claude-mem removal role (be893a0). Inert `hooks.state."context-mode@context-mode:..."` trust entries stay in `~/.codex/config.toml`.
**Outcome:** applied
**Ref:** ff930f4, 6e1d0c3, 9f4121c

## Q72 — interactive/retire-context-mode — hard-to-undo

**Question:** The removal role (Q71) has passed on eight hosts. macbook-pro-nickel, which only the nightly sweep may reach (coding-agent Q1101), and grokbot-box, which was offline, have not run it. Delete the role now, or after those two pass?
**Options considered:** delete now / delete after the next sweep reports both clean / leave it to the user
**Chosen:** delete now, in all three repos.
**Decided-by:** human
**Justification:** The user chose this when asked. On 2026-11-14, mac-mini-m2, mac-mini-m6, macbook-pro-m3, mac-studio-m3, archs-mac-mini, dev-server-frank-lume, supermicro and mac-mini-2018-omarchy each passed the role's final check, and a second run changed nothing. Code mode was on and the CLI was gone on each one. The OpenClaw step was confirmed on archs-mac-mini. macbook-pro-nickel and grokbot-box keep whatever context-mode they had, now unmanaged. No role updates it there or removes it. To clean either one, run the role from Q71's last commit by hand, through lume for nickel.
**Outcome:** applied
**Ref:** add8507
**Supersedes:** Q71 — only its plan to keep the role until every host passes.

## Q73 — interactive/retire-context-mode — correction

**Question:** Q72 says macbook-pro-nickel never ran the context-mode removal role. Is that true?
**Options considered:** —
**Chosen:** No. Only grokbot-box was never cleaned.
**Decided-by:** agent
**Justification:** The nightly `update-packages` sweep on mac-mini-m6 started at 2026-11-16T10:01Z. The role was deleted at 19:34Z, so that sweep ran the whole playbook, removal role included, on macbook-provision 3adcc6b or later. Its report gives macbook-pro-nickel "clean (ok=449 changed=8)". The role's last task fails on any leftover, so nickel passed. grokbot-box was skipped again, because its name did not resolve.
**Outcome:** applied
**Ref:** —
**Supersedes:** Q72 — only its claim that macbook-pro-nickel was not cleaned.

## Q74 — interactive/skills-fanout-gate — deviation

**Question:** The skills role's fan-out task reported `changed` on every run on a converged host. It ran `agent-sync sync` whenever `agent-sync status` exited non-zero, with `changed_when: true`, and the task comment said that exit code was the state diff. With agent-sync 1.3.0 it is not: `status` exits 2 on `variant-identical` entries (a real copy in an agent folder, identical to the Commons copy), and `sync` reports them as "could be re-linked" and leaves them. mac-mini-m2 carried 13 of them on 2026-11-17 (cua-*, gui-automation, herdr-gpui-browser, hindsight-coding-agent). How should the task decide `changed`?
**Options considered:** keep the rc gate and accept a permanent `changed` / re-link the copies with `agent-sync adopt` in the role / compare the `status --json` report before and after `sync`
**Chosen:** compare the report before and after. `sync` still runs only when `status` exits non-zero, and `changed` is true only when the report moved.
**Decided-by:** agent
**Justification:** The repo rule for self-updating tools (AGENTS.md "diff state, don't grep output") asks for exactly this. Measured on m2: the report was byte-identical across a no-op `sync`, and it differed after `sync` restored a deleted farm symlink. Re-linking in the role was rejected: the copies come from installers outside this role, which may write them again. A re-link would also fight those installers on every run. The 13 copies stay, and the role now reports them as unchanged. In the same change, the codex role's `retrust-watch.yml` gathers the `min` fact subset when facts are absent, following the homebrew and hindsight pattern. Without it, the documented single-role form `ansible localhost -m include_role -a name=skills` failed on `ansible_facts['system']`.
**Outcome:** applied
**Ref:** 6d43e87

## Q75 — interactive/pstack-role — tradeoff

**Question:** Same change as macbook-provision Q322: a `pstack` role that owns the Claude Code install of `pstack@cursor-plugins` and pins pstack's model rules. Does it apply here unchanged?
**Options considered:** mirror it / leave the Linux repos as they were
**Chosen:** Mirror it. The role is a straight copy: ponytail's Claude steps for the plugin, `~/.claude/rules/pstack-models.md`, and `~/.cursor/rules/pstack-models.mdc` only when `~/.cursor` exists. Both entries leave the claude-code role. Cursor still needs one manual `/add-plugin pstack` on the account.
**Decided-by:** human (mirror to Linux, and every design choice in macbook-provision Q322)
**Justification:** The rule to sync each provisioning commit to the other two repos, plus identical claude-code and ponytail roles here. `~/.cursor` and both rule paths are the same on Linux.
**Outcome:** applied
**Ref:** 3c4f011

## Q76 — interactive/skills-clone-timeout — tradeoff

**Question:** A fleet-wide playbook run on 2026-11-28 stopped in the skills role on 7 of 9 hosts. `skills add` hit its 300 s clone timeout on `tt-a1i/archify` and `manaflow-ai/cmux`, so every role after skills was skipped. How should the run get green?
**Options considered:** raise the CLI's clone timeout / rerun the hosts a few at a time with no change / drop the two sources
**Chosen:** `SKILLS_CLONE_TIMEOUT_MS=3600000` (60 min) on both skills install tasks. Mirror of macbook-provision Q323.
**Decided-by:** human (raise the timeout); agent (60 min, not the 30 min offered)
**Justification:** Measured alone on mac-mini-m2: a shallow cmux clone took 907 s (585 MB), and archify took 227 s (173 MB). Both sit near the 300 s limit even on an idle network, and eight hosts clone them at once in the nightly sweep. 30 min would leave only about 2× headroom over cmux's solo time. A rerun alone would fail again the next night.
**Outcome:** applied
**Ref:** 0e7f48f

## Q77 — interactive/tmux-head — tradeoff

**Question:** super-advisor 2.1.0 (OpenSWE/skills) runs in tmux only where tmux reports `#{pane_program_state}` (OSC 7501 program status). No stable tmux has it: 3.8 lacks it, and HEAD (`next-3.9`) has it. Frank asked for a newer tmux. Where does it come from, and on which hosts?
**Options considered:** wait for the 3.9 release and change nothing / link a hand build on one host only / build from HEAD on every host through the three provisioning repos
**Chosen:** HEAD on the whole fleet. The tmux role reads `tmux -V` and installs from HEAD when the version is below 3.9 and is not a `next-` build: apt installs the distro tmux and the build dependencies, then one shell task clones `tmux/tmux` to `~/github.com/tmux/tmux` and runs `autogen.sh`, `configure --prefix=/usr/local`, `make` and `sudo make install`; `/usr/local/bin` comes before `/usr/bin` on PATH, so the build shadows the package. A HEAD build never upgrades by itself, so the role carries a `shortcut:` comment: return it to the package manager alone when 3.9 is released.
**Decided-by:** human (HEAD on the whole fleet, picked over the two other options on 2026-11-28); agent (the version gate, the install method, no pinned commit)
**Justification:** A hand install would not hold: the role and the common package list both set tmux to the latest stable every night. The gate makes the role a no-op once a host has the build, and again once a stable 3.9 arrives, so no host rebuilds nightly. An unpinned HEAD means each host gets the commit of its install day; pinning one would need a bump on every upstream fix, for a build meant to last only until the release. A running tmux server keeps its old binary until it exits, and a new client may refuse to attach to it.
**Outcome:** applied
**Ref:** `roles/tmux/tasks/main.yml`; OpenSWE/skills `skills/super-advisor/VERBS.md` (Gates)

## Q78 — codex/shell-environment-policy — deviation

**Question:** Should the codex role pin Codex's `shell_environment_policy.inherit` to `"all"`, and how should it write the key?
**Options considered:** pin `"all"` / leave each host as it is; `community.general.ini_file` on the one key / `blockinfile`.
**Chosen:** One `ini_file` task sets only `inherit = "all"` in `~/.codex/config.toml` at 0600 under `no_log`. The `set` table and the other policy keys stay as each host has them. This is the same change as macbook-provision Q326, synced per the provisioning-repo rule.
**Decided-by:** human
**Justification:** On 2026-11-30, Frank asked for `inherit=all` in the codex role and confirmed the grilled plan, which includes the sync. `blockinfile` would add a second `[shell_environment_policy]` header wherever the table already exists, which is invalid TOML. `ini_file` edits that one line, or appends the table.
**Outcome:** applied
**Ref:** `roles/codex/tasks/main.yml`; macbook-provision Q326

## Q79 — copilot/path-order — tradeoff

**Question:** Plain `copilot` in a non-interactive shell (ssh commands, daemons, `zsh -lc`, the Claude Code Bash tool) ran mise's copilot shim and skipped the cliproxy-tier gateway shim in `~/.local/bin`; on a host with a classic PAT in `GITHUB_TOKEN` it then refused to start. Where should the fix that puts `~/.local/bin` back in front live?
**Options considered:** rewrite the mise role's shims line to `$HOME/.local/bin:$HOME/.local/share/mise/shims:$PATH` / a separate tagged line written by the copilot role, right after the mise line / leave the mise role's fix in place and only point to it from the copilot role
**Chosen:** The copilot role writes `export PATH="$HOME/.local/bin:$PATH"  # copilot role: …` into `~/.bashrc` right after the tagged mise shims line, above the `case $- in` guard. The mise role and `bootstrap.sh` keep their original lines.
**Decided-by:** human ("add this fix to macbook-provision/roles/copilot", then a grill whose recommendations Frank accepted on 2026-11-30)
**Justification:** Mirrors macbook-provision's entry for the same fix. On supermicro, `ssh supermicro 'command -v copilot'` returned mise's shim, because the mise role's shims line sits after its `~/.local/bin` line above the guard. The new line is not anchored with `$`, so the mise role's "Drop untagged copies" task leaves it alone. The older interactive line after `mise activate` stays in the mise role. Not run on supermicro yet: it gets the fix at its next provision run.
**Outcome:** applied
**Ref:** `roles/copilot/tasks/main.yml`

## Q80 — interactive/upstream-shared-mcp — scope

**Question:** Upstream macbook-provision adds `shared-mcp` (Q329): one loopback-HTTP google-workspace, jev and jev-chrome server per host as LaunchAgents, with Claude Code and the agent-sync Commons switched to them. Port it?
**Options considered:** port it as systemd user units / no role
**Chosen:** No role. AGENTS.md "Upstream" and README list it with the omitted roles. The upstream sync sha stays where it is.
**Decided-by:** agent
**Justification:** Upstream gates the role to mac-mini-m6 and mac-mini-m2 by hostname, so it does nothing on any host this repo provisions. Precedent Q38 and Q39: a macOS-only role is not ported and is listed with the omitted roles. If a Linux host later needs the shared servers, port it then as systemd user units.
**Outcome:** applied
**Ref:** (this commit); macbook-provision Q329; coding-agent Q1324

## Q81 — herdr/codex-pane-env — deviation

**Question:** Codex 0.172 runs commands in a shared daemon (`codex app-server --managed-daemon`) that keeps the variables of the pane that started it, so a Codex worker's `mux whoami` (super-advisor) named another, often closed, pane. Where should the pane's own variables be passed?
**Options considered:** leave it to the user's start command / widen `shell_environment_policy.inherit` in `~/.codex/config.toml` / have the `codex` shell function pass this pane's variables with `-c shell_environment_policy.set.<VAR>=…` (chosen)
**Chosen:** The `codex` function in `roles/herdr/tasks/main.yml` passes `TERM_PROGRAM`, `HERDR_ENV`, `HERDR_PANE_ID`, `HERDR_TAB_ID`, `HERDR_WORKSPACE_ID`, `HERDR_SOCKET_PATH`, `TMUX` and `TMUX_PANE`, each only when set, on both its `codex` and `codex-origin` paths.
**Decided-by:** human (Frank accepted option (c) of the super-advisor grill on 2026-11-30, and asked for a full live pair before release)
**Justification:** `set` merges with the user's own table and does not widen `inherit`, so the model's shell gets no other variable; it is the same mechanism super-advisor's Codex advisor row uses. Tested in zsh and bash with a fake `codex`: the flags appear inside a pane and nothing is added outside one. Live on mac-mini-m2 with `codex -m deepseek-v4.1-flash`: a worker in Herdr and one in tmux each found their own pane and ran a full advisor pair to `stop the advisor`. Skills repo entry: super-advisor Q115.
**Outcome:** applied
**Ref:** `roles/herdr/tasks/main.yml`

## Q82 — interactive/upstream-macos-only-roles — scope

**Question:** Upstream macbook-provision has three macOS-only roles that this repo never listed with its omitted roles: `gui-env` (Q325), `spotlight-exclusions` (Q320) and `control-plane-hardening` (coding-agent Q553). Port them or list them?
**Options considered:** port each / list them with the omitted roles
**Chosen:** No roles. AGENTS.md "Upstream" and README list them with the omitted roles. The upstream sync sha stays where it is.
**Decided-by:** agent
**Justification:** `gui-env` writes launchd session variables for macOS GUI apps, `spotlight-exclusions` edits the macOS Spotlight privacy list, and `control-plane-hardening` runs only on the three control-plane Macs. None has a Linux counterpart that the hosts here need. Precedent Q38, Q39, Q80: a macOS-only role is not ported and is listed with the omitted roles. Frank asked for this bookkeeping on 2026-11-30.
**Outcome:** applied
**Ref:** (this commit); macbook-provision Q320, Q325; coding-agent Q553

## Q83 — herdr/cline-local-backend — deviation

**Question:** Cline's TUI runs every session's commands in one shared hub daemon that keeps the variables of the pane that started it, so a Cline worker's `mux whoami` (super-advisor) named another pane. How should Cline be started in a Herdr or tmux pane?
**Options considered:** leave it as is (Cline unsupported in super-advisor) / `CLINE_SESSION_BACKEND_MODE=local` / a `cline` shell function that adds `--data-dir ~/.cline/data` to a TUI start in a pane (chosen)
**Chosen:** The `herdr` role defines `cline()` next to `codex()`. Inside a Herdr or tmux pane, a start with no arguments or with options only gets `--data-dir "$HOME/.cline/data"`; subcommands (`cline history`, `cline auth` …), prompt runs and starts outside a pane are unchanged.
**Decided-by:** human (Frank accepted Q3 to Q6 of the super-advisor grill on 2026-11-30)
**Justification:** Cline 3.0.76's TUI sets its backend to `auto` itself, so the environment variable is ignored; `--data-dir` turns on its sandbox, which forces a local backend, and at Cline's default folder keeps the login, settings and history. Subcommands reject the flag ("unknown option '--data-dir'"), so the function adds it to TUI starts only. Tested in zsh and bash with a fake `cline`. Live on mac-mini-m2: a Cline worker started through the function ran a full super-advisor pair in Herdr. Skills repo entry: super-advisor Q117.
**Outcome:** applied
**Ref:** `roles/herdr/tasks/main.yml`

## Q84 — git-hooks/global-ty-pre-commit — port

**Question:** Port macbook-provision's new `git-hooks` role (its Q333) here?
**Options considered:** port as is / skip
**Chosen:** Ported as is: the role sets a global `core.hooksPath=~/.config/git/hooks`; its one script, linked under every hook name, runs `uvx ty check --ignore import-not-found --force-exclude` on the staged `.py` files as `pre-commit` (blocks on errors, warns and passes when uvx or ty cannot run), then hands every hook name to the repo's own hook or to `git lfs`. The script already looks for uvx in `/usr/bin` and `~/.local/bin`. The README's `pre-commit install` now runs with `GIT_CONFIG_GLOBAL=/dev/null`, since pre-commit refuses to install while a core.hooksPath is set.
**Decided-by:** human (Frank, grill on 2026-12-01: rolled out by the three provisioning repos to every host he owns)
**Justification:** The coding-agent rule keeps the three provisioning repos in sync. The script is POSIX sh and needs nothing Mac-only. Full reasoning, tests and baseline: macbook-provision Q333.
**Outcome:** applied
**Ref:** `roles/git-hooks/`; macbook-provision Q333
**Supersedes:** —

## Q85 — git-hooks/own-hosts-gate — deviation

**Question:** Q84 put the `git-hooks` role in `main.yml` with no condition. The nightly `update-packages` sweep on m6 also provisions archs-mac-mini, dev-server-frank-lume and macbook-pro-nickel, and Frank set the scope to his own hosts. How should the role stay off the company hosts?
**Options considered:** a denylist of company hosts / an allowlist of Frank's own hosts (chosen)
**Chosen:** `tasks/main.yml` includes `install.yml` only when `hostname -s` is in `git_hooks_hosts` (`defaults/main.yml`): mac-mini-m6, mac-mini-m2, macbook-pro-m3, mac-studio-m3, mac-mini-2018-omarchy, supermicro, and grokbot-box under both `grokbot-box` and `grok-bot-vm`, because its short hostname was not seen (offline on 2026-12-01).
**Decided-by:** human (Frank, grill Q2: own hosts only); agent (allowlist over denylist, the `hostname -s` gate as in `shared-mcp`)
**Justification:** An allowlist keeps a new company host out by default. The role reached no company host before this gate: it was pushed and run by hand on the six own hosts, and the next sweep runs after this commit. Tested on m6: the gated role changed nothing on a converged host, and an empty `git_hooks_hosts` skipped it. A bare environment (`env -i HOME=$HOME PATH=/usr/bin:/bin`) still blocked a bad commit on m6 and supermicro, so a job started by launchd or cron gets the check.
**Outcome:** applied
**Ref:** `roles/git-hooks/`
**Supersedes:** —

## Q86 — git-hooks/scope-and-fail-open — deviation

**Question:** Three gaps in the first `git-hooks` rollout: the host allowlist named grokbot-box under two guessed hostnames; the hook also checked staged `.pyi` files; and uv's own exit 1 (ty cannot be launched) was read as ty errors, so it blocked the commit instead of failing open.
**Options considered:** keep the guesses / list only the six hosts that were deployed and checked (chosen); keep `.pyi` / staged `.py` only, as the grill said (chosen); block on any exit 1 / block only on exit 1 with ty's own `Found N diagnostic(s)` line (chosen)
**Chosen:** `git_hooks_hosts` lists the six hosts only. grokbot-box stays unreachable and not deployed; add its `hostname -s` when it answers. The pathspec is `'*.py'`. The hook captures ty's output, prints it, and blocks only when ty exits 1 and its output has a `^Found [0-9]+ diagnostics?$` line. Any other non-zero exit prints a warning and lets the commit through.
**Decided-by:** advisor
**Justification:** The grill confirmed six hosts and "staged .py files", nothing more. uv exits 1 when it cannot spawn ty, the same code ty uses for errors, so the exit code alone cannot tell them apart. ty's summary line can. A test matrix of 10 cases, each staging a new file, passes: no .py staged, a good file with a space in its name, a missing import, a bad file (blocks), a .pyi only (passes), offline with an empty uv cache (passes; the `ty --version` probe fails first), a fake uvx that passes the probe and then exits 1 with no verdict (passes), no uvx (passes), a bare `env -i` environment with a bad file (blocks), and a repo hook that blocks (blocks). The previous hook fails the runner case.
**Outcome:** applied
**Ref:** `roles/git-hooks/files/hook`, `roles/git-hooks/defaults/main.yml`
**Supersedes:** the host list of Q85

## Q87 — git-hooks/pin-output-format — deviation

**Question:** Q86 blocks only when ty's output has its `Found N diagnostic(s)` line. A repo whose ty config sets `[terminal] output-format` to `github`, `gitlab` or `junit` prints no such line, so real errors passed. Does forced color break the match too?
**Options considered:** trust the exit code alone (uv's launch failure and ty's errors share exit 1) / parse JSON output (needs a parser the hook does not have) / pin `--output-format concise --color never` on the command line and keep the summary match (chosen)
**Chosen:** The hook runs `uvx ty check --ignore import-not-found --force-exclude --no-progress --output-format concise --color never -- <files>`. Command-line options beat the repo's `pyproject.toml` or `ty.toml` settings. Limit, documented in the script: the verdict rests on ty keeping its summary wording.
**Decided-by:** advisor
**Justification:** Tested in a scratch repo with a bad staged file. The previous hook let the commit through with `output-format` set to github, gitlab or junit in `pyproject.toml`, or github in `ty.toml`; it blocked with full or concise. The new hook blocks in all those cases and with `FORCE_COLOR=1 CLICOLOR_FORCE=1`. ty leaves piped output uncolored under those variables, and even `--color always` prints the summary line without color codes. The 10-case matrix of Q86 still passes, including the uv exit-1 runner failure (fails open).
**Outcome:** applied
**Ref:** `roles/git-hooks/files/hook`
**Supersedes:** —

## Q88 — direnv/whitelist-fleet-envrc — port

**Question:** direnv ties an allow to an `.envrc`'s content hash, so a `git pull` that edits `~/coding-agent/.envrc` (board names, coding-agent Q1456, Q1503) blocks it until someone runs `direnv allow` or the hindsight role's allow step runs again. How do the fleet repos' `.envrc` files stay allowed?
**Options considered:** a one-time `direnv allow` / a git `post-merge` hook per clone (misses checkout and rebase) / rely on the hindsight role's allow step at the next run / `[whitelist] exact` in `~/.config/direnv/direnv.toml` (chosen)
**Chosen:** the direnv role writes the whole `~/.config/direnv/direnv.toml` with `[whitelist] exact` for `$HOME/coding-agent/.envrc`, `$HOME/personal-agent/.envrc` and `$HOME/.agents/.envrc`, on every host, with no presence check. The hindsight role's allow step stays as it is: it does nothing for these three and still allows the other channel `.envrc` files.
**Decided-by:** user (grilling session, "yes to all, plus ~/.agents/")
**Justification:** only soulmachine can push to the three repos; tenants can open PRs to `dot-agents` but cannot push, so a merged PR is the only way their text reaches `~/.agents/.envrc`. That makes trusting any content an accepted cost. `exact`, not `prefix`, so a nested `.envrc` still needs an allow. A path entry holds no data, and direnv ignores one whose file is absent, so listing `personal-agent` on a host that may not hold it is safe. Ported from macbook-provision Q341.
**Outcome:** applied
**Ref:** `roles/direnv/tasks/main.yml`
**Supersedes:** —

## Q89 — paseo+codex/retire-follow-up-plugin — port

**Question:** port upstream Q345, which retires the paseo `follow-up` plugin and the codex role's hook-set trust path.
**Options considered:** —
**Chosen:** the same edits as upstream: follow-up leaves the paseo role's tracked-plugin loop and README; the codex role drops `HOOK_SETS`, the stale-trust cleanup, `codex_retrust_hooks` and the hooks.json watch. The retrust helper and both templates are copied from upstream unchanged.
**Decided-by:** user (upstream Q345)
**Justification:** see upstream Q345. The one-time fleet sweep there also covers this repo's hosts.
**Outcome:** applied
**Ref:** `roles/paseo`, `roles/codex`, `.pre-commit-config.yaml`
**Supersedes:** —

## Q90 — paseo+codex/follow-up-sweep-outcome — port

**Question:** port upstream Q346, which records the Q345 sweep outcome and corrects two of its claims.
**Options considered:** —
**Chosen:** no code change. On this repo's host the upstream Q345 sweep removed follow-up, dropped its four trust entries in `~/.codex/config.toml` and deleted its `plugin-data` folder. The codex role ran with 0 failures, and its path unit watches only the ponytail cache. Upstream Q346 also corrects Q345 on two points: `paseo plugin remove` deletes the hook entries itself, and a hooks.json hook's hash differs per host because its command embeds `$HOME`.
**Decided-by:** agent (upstream Q346)
**Justification:** see upstream Q346.
**Outcome:** applied
**Ref:** upstream Q345, Q346; this repo's Q89
**Supersedes:** Q89 — its outcome only

## Q91 — apt/cua-spaces-cli-link — deviation

**Question:** The Cua Spaces GUI app (`cua-spaces` .deb, installed by hand on supermicro) bundles the `cua` CLI at `/opt/Cua Spaces/resources/native/cua` but puts nothing on PATH. Q8 skipped upstream's cua role. Should the playbook expose the CLI?
**Options considered:** a ported cua role / one gated symlink task in the apt role / nothing
**Chosen:** The apt role links `~/.local/bin/cua` to the bundled CLI when that file exists, like its `fd` link. The playbook still does not install the app, so the cua role stays omitted.
**Decided-by:** human (Frank asked for the link on 2026-12-09)
**Justification:** One link, skipped on hosts without the app. Upstream's cua role is macOS TCC and CuaDriver work with no Linux counterpart.
**Outcome:** applied
**Ref:** (this commit); Q8
**Supersedes:** —

## Q92 — cua/port-with-spaces-app — port

**Question:** Port upstream's `cua` role (Q8 skipped it). Upstream installs only cua-driver, starts its daemon and checks macOS TCC; Frank also wants the Cua Spaces app on Linux.
**Options considered:** driver only / driver plus CLI / driver plus the full app (`install.sh --app-only` or a direct download)
**Chosen:** A `cua` role after `playwright-cli`, on hosts with a session `.desktop` file and `graphical.target` only. It installs the latest Cua Spaces `.deb` from upstream's `release-artifacts.json` (sha256-checked), turns off the app's own updater (`autoUpdate`/`autoInstall` false in `~/.config/Cua Spaces/settings.json`) and deletes any update it downloaded, so the playbook owns upgrades. It holds the upgrade while `dpkg -V` shows `native/cua` changed: supermicro runs a local build with the ZFS rootfs fix (trycua/cua PR #9308, open). It links the app's CLI to `~/.local/bin/cua` (the Q91 tasks move here from the apt role), installs cua-driver with upstream's installer (`CUA_DRIVER_NO_TEST`, `CUA_DRIVER_NO_MODIFY_PATH`) and updates it with `update --apply` on a version diff. `cua connect setup` (plain and `--cua-driver`, `--mcp-command` in `~/.local/bin`, no `--force`) writes the MCP entries and skills when a version changed or `~/.cua/agent-setup.json` is missing. Sign-in and `cua host setup` stay manual; post_tasks warns, without failing, when `~/.cua/host/host.json` is missing. Dropped: TCC, Apple `container`, the daemon start, `/dev/uinput` access.
**Decided-by:** human (grilling session with Frank, 2026-12-10)
**Justification:** `install.sh --app-only` cannot pin the app, picks `.deb` or AppImage silently and can run a QEMU setup no flag skips; the manifest gives version and checksum in one read. Sign-in has no unattended path (browser, device code or one-time pair code). `/dev/uinput` lets the user inject input into any session; nothing needs background pixel input yet.
**Outcome:** applied
**Ref:** (this commit); Q8, Q91; upstream roles/cua, Q180
**Supersedes:** Q91 — the link now lives in the cua role

## Q93 — cua/restart-after-upgrade — port

**Question:** port macbook-provision ab0a65a (Q349): after an app upgrade the old cua daemon keeps running and the new CLI refuses it, so `cua mcp` fails (seen on mac-mini-m6). On Linux the same daemon is the parent of every running local Space's VM (supermicro's us-options-trading microVM runs under it), so a blind `cua daemon stop` would cut a VM's power.
**Options considered:** always restart / restart only when no local Space runs / never restart
**Chosen:** after an upgrade, `roles/cua/tasks/restart.yml` reads `cua spaces ls --json`. With no running local Space it runs `cua daemon stop` and, if the app was open, quits it and reopens it with `systemd-run --user` (the user manager carries the session's display). With a running Space it changes nothing and warns with the Space ids and the manual steps.
**Decided-by:** user asked for the port (2026-12-10); agent for the running-Space guard
**Justification:** a later `cua mcp` starts a fresh daemon from the new CLI, so stopping the old one is enough when nothing runs on it. The guard was tested on supermicro with us-options-trading running: it skipped the restart, warned, and the daemon kept its pid. The restart branch itself has not run on Linux.
**Outcome:** applied
**Ref:** (this commit); Q92; macbook-provision Q349 (ab0a65a)
**Supersedes:** —

## Q94 — nodejs/repair-globals-without-commands — port

**Question:** Port macbook-provision Q351: on every run, reinstall npm globals whose commands are missing, which an interrupted Node upgrade leaves behind?
**Options considered:** port / skip (Linux hosts were not affected on 2026-12-19)
**Chosen:** port, with the same script and tasks.
**Decided-by:** agent (2026-12-19, provisioning repos stay in sync)
**Justification:** this nodejs role has the same upgrade reinstall and the same gap. The detector reports nothing on supermicro. The role itself was not run here.
**Outcome:** applied
**Ref:** (this commit); macbook-provision Q351
**Supersedes:** —

## Q95 — paseo/restart-on-stale-node — port

**Question:** Port macbook-provision Q352: restart the Paseo daemon when it runs on a Node other than the current one?
**Options considered:** port / skip
**Chosen:** port. The systemd restart task also restarts when the probe prints `stale`. The probe runs under bash, because dash may lack `pipefail`.
**Decided-by:** agent (2026-12-19)
**Justification:** same reason as Q352. The probe prints nothing on supermicro, whose daemon runs on the current Node 26.15.1. The role itself was not run here.
**Outcome:** assumed
**Ref:** (this commit); macbook-provision Q352
**Supersedes:** —
