#!/usr/bin/env python3
"""Settle a Codex plugin's cache folder, then re-trust its hooks that Codex marks `modified`.

Usage: codex-plugin-retrust.py <plugin>@<marketplace> [--if-rebuilt]
       codex-plugin-retrust.py <hook set>
       codex-plugin-retrust.py --self-test

A <hook set> (no `@`) names hooks outside any plugin, in ~/.codex/hooks.json, by their exact command
(HOOK_SETS). Those are trusted when `untrusted` or `modified`, by the user's choice
(macbook-provision Q339); there is no cache to settle. Codex keys them by position in hooks.json,
so the watcher also runs on each hooks.json change, and a trust the set left behind at an old
position is dropped.

--if-rebuilt is the watcher's fast path (tasks/retrust-watch.yml, coding-agent Q899): every Codex
session start touches the watched cache folder, and a rebuild always drops the `.npmrc` guard this
script writes, so a guard in every version folder means nothing changed since the last settle and
the script exits at once. A plugin without package.json never gets a guard, so it takes the full path.

`codex plugin marketplace upgrade` rebuilds ~/.codex/plugins/cache/<marketplace>/<plugin>/<version>
whenever upstream moves. That changes every hook's content hash, so Codex stops running the hooks
until they are trusted again, and for an npm plugin it drops the `.npmrc` guard: the plugin's
next dependency install writes node_modules/.bin symlinks, which Codex refuses to hash ("unsupported
plugin entry type"). Re-trusting automatically was Frank's call on 2026-10-29 (coding-agent Q759):
upstream changes to these plugins run without a review. A hook never trusted (`untrusted`) is left
alone, so the first review after an install stays manual.

Prints one line per change, then `changed` or `ok`.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time
import tomllib

# The paseo follow-up plugin's four hooks (server/agent-hooks.ts in paseo-follow-up).
_FOLLOW_UP = os.path.expanduser("~/.paseo/plugin-data/follow-up/agent-hook.mjs")
HOOK_SETS = {
    "paseo-follow-up": f"if [ -f '{_FOLLOW_UP}' ]; then node '{_FOLLOW_UP}'; fi # paseo-follow-up-hook",
}


def set_trust(text, key, hashes):
    """Set key's trusted hashes ([] removes them), keeping its other lines such as `enabled`.
    A table left empty is dropped."""
    m = re.search(r'^\[hooks\.state\."' + re.escape(key) + r'"\]\n((?:(?!\[).*\n?)*)', text, re.M)
    body = [line for line in (m.group(1).splitlines() if m else []) if line.strip() and not line.startswith("trusted_")]
    body += [f'{k} = "{v}"' for k, v in zip(["trusted_hash", "trusted_content_hash"], hashes)]
    new = f'[hooks.state."{key}"]\n' + "".join(line + "\n" for line in body) + "\n" if body else ""
    return text[:m.start()] + new + text[m.end():] if m else text.rstrip("\n") + "\n\n" + new


def stale(text, hs):
    """hooks.json keys that still trust one of this hook set's hashes, at a position it has left.
    Codex keys hooks.json hooks by position, and follow-up re-appends its hooks on each reconcile."""
    keys, ours = {h["key"] for h in hs}, {h["currentHash"].split("/")[0] for h in hs}
    prefix = os.path.expanduser("~/.codex/hooks.json") + ":"
    found = re.findall(r'^\[hooks\.state\."([^"]+)"\]\n(?:(?!\[).*\n)*?trusted_hash = "([^"]*)"', text, re.M)
    return [k for k, v in found if k.startswith(prefix) and k not in keys and v in ours]


def self_test():
    """set_trust and stale on a sample config.toml (pre-commit runs this)."""
    k = os.path.expanduser("~/.codex/hooks.json") + ":stop:"
    t = f'[features]\nhooks = true\n\n[hooks.state."{k}0:0"]\nenabled = true\ntrusted_hash = "sha256:old"\n\n' \
        f'[hooks.state."{k}5:0"]\ntrusted_hash = "sha256:FU"\n\n[projects."/x"]\ntrust_level = "trusted"\n'
    a = set_trust(t, k + "0:0", ["sha256:new"])  # a table with `enabled` keeps it, and gets one hash
    assert tomllib.loads(a)["hooks"]["state"][k + "0:0"] == {"enabled": True, "trusted_hash": "sha256:new"}
    b = set_trust(a, k + "6:0", ["sha256:FU", "sha256:C"])  # a new table, with a content hash
    assert tomllib.loads(b)["hooks"]["state"][k + "6:0"] == {"trusted_hash": "sha256:FU", "trusted_content_hash": "sha256:C"}
    hs = [{"key": k + "6:0", "currentHash": "sha256:FU/sha256:C"}]  # the hook moved from 5:0 to 6:0
    assert stale(b, hs) == [k + "5:0"]
    c = set_trust(b, k + "5:0", [])  # dropping the stale hash drops the emptied table, and nothing else
    d = tomllib.loads(c)
    assert sorted(d["hooks"]["state"]) == [k + "0:0", k + "6:0"] and d["projects"]["/x"] and stale(c, hs) == []
    assert tomllib.loads(set_trust(c, k + "0:0", []))["hooks"]["state"][k + "0:0"] == {"enabled": True}
    print("self-test ok")


if sys.argv[1:] == ["--self-test"]:
    self_test()
    sys.exit(0)

plugin = sys.argv[1]
codex = shutil.which("codex") or sys.exit("codex not on PATH")
config = os.path.expanduser("~/.codex/config.toml")
changed = False
if "@" in plugin:
    name, market = plugin.split("@")
    dirs = sorted(glob.glob(os.path.expanduser(f"~/.codex/plugins/cache/{market}/{name}/*/")))
    retrust = {"modified"}
    def mine(h):
        return h["key"].startswith(plugin + ":")
else:
    command, dirs, retrust = HOOK_SETS[plugin], [], {"untrusted", "modified"}
    def mine(h):
        return h.get("command") == command
if "--if-rebuilt" in sys.argv[2:] and dirs and all(os.path.exists(d + ".npmrc") for d in dirs):
    print("ok")
    sys.exit(0)

for d in dirs:
    if os.path.exists(d + "package.json") and not os.path.exists(d + ".npmrc"):
        with open(d + ".npmrc", "w") as f:
            f.write("bin-links=false\n")
        print(f"guard {d}")
        changed = True
    links = [os.path.join(r, f) for r, ds, fs in os.walk(d) for f in fs + ds if os.path.islink(os.path.join(r, f))]
    for link in links:
        os.unlink(link)
    if links:
        print(f"removed {len(links)} symlinks in {d}")
        changed = True


def hooks():
    p = subprocess.Popen([codex, "app-server"], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.DEVNULL, text=True)
    stdin, stdout = p.stdin, p.stdout
    assert stdin and stdout  # both PIPE above

    def call(i, method, params):
        stdin.write(json.dumps({"jsonrpc": "2.0", "id": i, "method": method, "params": params}) + "\n")
        stdin.flush()
        for line in stdout:
            msg = json.loads(line)
            if msg.get("id") == i:
                return msg

    call(1, "initialize", {"clientInfo": {"name": "codex-plugin-retrust", "version": "1"}})
    stdin.write(json.dumps({"jsonrpc": "2.0", "method": "initialized"}) + "\n")
    stdin.flush()
    r = call(2, "hooks/list", {})
    p.kill()
    return [h for d in r["result"]["data"] for h in d["hooks"] if mine(h)]


hs = hooks()
text = open(config).read()
todo = [h for h in hs if h["trustStatus"] in retrust]
old = [] if "@" in plugin else stale(text, hs)
if todo or old:
    shutil.copy(config, f"{config}.bak-hooktrust-{time.strftime('%Y%m%d%H%M%S')}")
    for h in todo:
        text = set_trust(text, h["key"], h["currentHash"].split("/"))
        print(f"trust {h['key']}")
    for k in old:
        text = set_trust(text, k, [])
        print(f"drop stale trust {k}")
    tomllib.loads(text)  # never write a config.toml Codex cannot parse
    open(config, "w").write(text)
    hs = hooks()
    left = [h["key"] for h in hs if h["trustStatus"] in retrust] + ([] if "@" in plugin else stale(text, hs))
    assert not left, f"still not settled after re-trust: {left}"
    changed = True

print("changed" if changed else "ok")
