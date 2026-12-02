// L44 ronde 3 — lint/format check lokal (dipakai job lint di ci.yml).
// Memeriksa semua file .js di repo: (1) sintaks valid (node --check),
// (2) tanpa trailing whitespace, (3) diakhiri newline. Exit 1 bila ada masalah.
const { execSync } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');

const files = [];
function walk(dir) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (e.name === 'node_modules' || e.name === '.git') continue;
    const p = path.join(dir, e.name);
    if (e.isDirectory()) walk(p);
    else if (p.endsWith('.js')) files.push(p);
  }
}
walk('.');

let masalah = 0;
for (const f of files) {
  try {
    execSync(`node --check ${f}`, { stdio: 'pipe' });
  } catch {
    console.log(`FAIL ${f}: sintaks tidak valid`);
    masalah++;
    continue;
  }
  const src = fs.readFileSync(f, 'utf8');
  if (/[ \t]+$/m.test(src)) {
    console.log(`FAIL ${f}: trailing whitespace`);
    masalah++;
  }
  if (!src.endsWith('\n')) {
    console.log(`FAIL ${f}: tidak diakhiri newline`);
    masalah++;
  }
  if (masalah === 0) console.log(`OK   ${f}`);
}
console.log(masalah === 0 ? `lint OK: ${files.length} file` : `lint GAGAL: ${masalah} masalah`);
process.exit(masalah === 0 ? 0 : 1);
