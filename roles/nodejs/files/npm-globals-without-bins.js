// Prints, one per line, the npm globals under the current Node whose commands are missing from
// `npm prefix -g`/bin, as `name@version` (bare `name` when package.json is unreadable).
// npm links commands only after it has unpacked every package, so an `npm install -g` cut short
// leaves folders that `npm ls -g` lists and a reinstall at the same version skips (m6, 2026-12-19).
// Usage: node npm-globals-without-bins.js <npm root -g> <npm prefix -g>/bin
const fs = require("fs");
const path = require("path");

const [root, binDir] = process.argv.slice(2);
const names = fs.readdirSync(root).flatMap((d) =>
  d.startsWith("@") ? fs.readdirSync(path.join(root, d)).map((s) => `${d}/${s}`) : [d]);

for (const name of names) {
  if (name === "npm" || name === "corepack" || name.startsWith(".")) continue;
  let pkg;
  try {
    pkg = JSON.parse(fs.readFileSync(path.join(root, name, "package.json"), "utf8"));
  } catch {
    console.log(name);
    continue;
  }
  const bin = typeof pkg.bin === "string" ? { [name.split("/").pop()]: pkg.bin } : pkg.bin || {};
  const missing = Object.keys(bin).some((cmd) => {
    try { fs.lstatSync(path.join(binDir, cmd)); return false; } catch { return true; }
  });
  if (missing) console.log(`${name}@${pkg.version}`);
}
