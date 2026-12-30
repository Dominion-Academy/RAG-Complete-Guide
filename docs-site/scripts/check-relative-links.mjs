import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', 'dist');

if (!fs.existsSync(root)) {
  console.error(`Build directory not found: ${root}`);
  process.exit(1);
}

const htmlFiles = [];

function walk(dir) {
  for (const name of fs.readdirSync(dir)) {
    const file = path.join(dir, name);
    const stat = fs.statSync(file);
    if (stat.isDirectory()) walk(file);
    else if (name.endsWith('.html')) htmlFiles.push(file);
  }
}

walk(root);

const failures = [];

for (const file of htmlFiles) {
  const relativeFile = path.relative(root, file).split(path.sep).join('/');
  const pagePath = '/' + relativeFile.replace(/index\.html$/, '');
  const html = fs.readFileSync(file, 'utf8');

  for (const match of html.matchAll(/(?:href|src)="(\.\.?\/[^"#?]*)"/g)) {
    const href = match[1];
    const resolved = new URL(href, 'https://example.org' + pagePath).pathname;
    let target = path.join(root, resolved);

    if (resolved.endsWith('/')) target = path.join(target, 'index.html');
    else if (!path.extname(target)) target = path.join(target, 'index.html');

    if (!fs.existsSync(target)) {
      failures.push(`${relativeFile}: ${href} -> ${resolved}`);
    }
  }
}

if (failures.length > 0) {
  console.error('Broken relative links:\n' + [...new Set(failures)].join('\n'));
  process.exit(1);
}

console.log(`OK: relative links in ${htmlFiles.length} HTML files resolve to built files`);
