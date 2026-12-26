#!/usr/bin/env node
// Writes offline-files.json: every file that the offline button saves, with its size and hash. Run it after each change
// to a page, before you commit. The button can't save a page that doesn't match this list. It has no dependencies.
// Only files that Git knows are listed, so run "git add" on a new page first. Downloads and private files stay out.
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";

const USAGE = `Usage: node scripts/build-offline-list.mjs [--check]

  --check   change nothing, and fail if offline-files.json is out of date`;

let opt;
try {
  opt = parseArgs({ options: { check: { type: "boolean" } } }).values;
} catch (e) {
  console.error(`${e.message}\n\n${USAGE}`);
  process.exit(2);
}

const folder = fileURLToPath(new URL("..", import.meta.url));
const target = join(folder, "offline-files.json");
// The site is the pages in the top folder, and duplicates.md, which the roadmap links to.
// The worker and the list must always come from the internet, or the site could never change them.
const names = execFileSync("git", ["ls-files", "-z"], {
  cwd: folder,
  encoding: "utf8",
})
  .split("\0")
  .filter(
    (name) =>
      /^([\w-]+\.(html|css|js)|duplicates\.md)$/.test(name) &&
      name !== "sw.js" &&
      existsSync(join(folder, name)),
  )
  .sort();

const files = names.map((name) => {
  const content = readFileSync(join(folder, name));
  return {
    url: name,
    bytes: content.length,
    hash: createHash("sha256").update(content).digest("hex"),
  };
});

// A page that is linked but not listed would be missing without internet, and the button would still say "saved".
const missing = new Set();
for (const name of names.filter((name) => name.endsWith(".html")))
  for (const [, link] of readFileSync(join(folder, name), "utf8").matchAll(
    /(?:href|src)\s*=\s*["']?(?:\.\/)?([\w-]+\.(?:html|css|js|md))(?=["'\s#?>])/g,
  ))
    if (!names.includes(link)) missing.add(`${name} links to ${link}`);
if (missing.size) {
  console.error(
    `Not in the list. Is the file missing, or not added to Git?\n  ${[...missing].join("\n  ")}`,
  );
  process.exit(1);
}

const version = createHash("sha256")
  .update(JSON.stringify(files))
  .digest("hex")
  .slice(0, 16);
const bytes = files.reduce((total, file) => total + file.bytes, 0);
const text = `${JSON.stringify({ version, bytes, files }, null, 1)}\n`;
if (opt.check) {
  let current;
  try {
    current = readFileSync(target, "utf8");
  } catch {}
  // Compare the data, so that a formatter may change the layout of the file.
  const data = (json) => JSON.stringify(JSON.parse(json || "null"));
  if (data(current) !== data(text)) {
    console.error(`${target} is out of date. Run this script without --check.`);
    process.exit(1);
  }
  console.log(`${target} is up to date.`);
} else {
  writeFileSync(target, text);
  console.log(
    `${target}: ${files.length} files, ${(bytes / 1e6).toFixed(2)} MB`,
  );
}
