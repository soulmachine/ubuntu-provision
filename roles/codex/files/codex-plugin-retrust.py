#!/usr/bin/env python3
"""Settle a Codex plugin's cache folder, then re-trust its hooks that Codex marks `modified`.

Usage: codex-plugin-retrust.py <plugin>@<marketplace> [--if-rebuilt]
       codex-plugin-retrust.py --self-test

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


def set_trust(text, key, hashes):
    """Set key's trusted hashes ([] removes them), keeping its other lines such as `enabled`.
    A table left empty is dropped."""
    m = re.search(r'^\[hooks\.state\."' + re.escape(key) + r'"\]\n((?:(?!\[).*\n?)*)', text, re.M)
    body = [line for line in (m.group(1).splitlines() if m else []) if line.strip() and not line.startswith("trusted_")]
    body += [f'{k} = "{v}"' for k, v in zip(["trusted_hash", "trusted_content_hash"], hashes)]
    new = f'[hooks.state."{key}"]\n' + "".join(line + "\n" for line in body) + "\n" if body else ""
    return text[:m.start()] + new + text[m.end():] if m else text.rstrip("\n") + "\n\n" + new


def self_test():
    """set_trust on a sample config.toml (pre-commit runs this)."""
    k = "p@m:hooks/hooks.json:stop:"
    t = f'[features]\nhooks = true\n\n[hooks.state."{k}0:0"]\nenabled = true\ntrusted_hash = "sha256:old"\n\n' \
        f'[hooks.state."{k}5:0"]\ntrusted_hash = "sha256:FU"\n\n[projects."/x"]\ntrust_level = "trusted"\n'
    a = set_trust(t, k + "0:0", ["sha256:new"])  # a table with `enabled` keeps it, and gets one hash
    assert tomllib.loads(a)["hooks"]["state"][k + "0:0"] == {"enabled": True, "trusted_hash": "sha256:new"}
    b = set_trust(a, k + "6:0", ["sha256:FU", "sha256:C"])  # a new table, with a content hash
    assert tomllib.loads(b)["hooks"]["state"][k + "6:0"] == {"trusted_hash": "sha256:FU", "trusted_content_hash": "sha256:C"}
    c = set_trust(b, k + "5:0", [])  # dropping a table's hash drops the emptied table, and nothing else
    d = tomllib.loads(c)
    assert sorted(d["hooks"]["state"]) == [k + "0:0", k + "6:0"] and d["projects"]["/x"]
    assert tomllib.loads(set_trust(c, k + "0:0", []))["hooks"]["state"][k + "0:0"] == {"enabled": True}
    print("self-test ok")


if sys.argv[1:] == ["--self-test"]:
    self_test()
    sys.exit(0)

plugin = sys.argv[1]
name, market = plugin.split("@")
codex = shutil.which("codex") or sys.exit("codex not on PATH")
config = os.path.expanduser("~/.codex/config.toml")
changed = False
dirs = sorted(glob.glob(os.path.expanduser(f"~/.codex/plugins/cache/{market}/{name}/*/")))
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
    return [h for d in r["result"]["data"] for h in d["hooks"] if h["key"].startswith(plugin + ":")]


hs = hooks()
text = open(config).read()
todo = [h for h in hs if h["trustStatus"] == "modified"]
if todo:
    shutil.copy(config, f"{config}.bak-hooktrust-{time.strftime('%Y%m%d%H%M%S')}")
    for h in todo:
        text = set_trust(text, h["key"], h["currentHash"].split("/"))
        print(f"trust {h['key']}")
    tomllib.loads(text)  # never write a config.toml Codex cannot parse
    open(config, "w").write(text)
    hs = hooks()
    left = [h["key"] for h in hs if h["trustStatus"] == "modified"]
    assert not left, f"still modified after re-trust: {left}"
    changed = True

print("changed" if changed else "ok")
