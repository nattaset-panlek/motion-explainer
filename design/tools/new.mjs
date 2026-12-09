#!/usr/bin/env node
// Start a piece from a template and inline tokens.css → one self-contained HTML file.
// Usage: node tools/new.mjs <mono|swiss|clear|doc> <out.html>
import {readFileSync, writeFileSync, mkdirSync} from 'node:fs';
import {dirname, join} from 'node:path';
import {fileURLToPath} from 'node:url';

const T = join(dirname(fileURLToPath(import.meta.url)), '..', 'templates');
const map = {mono: 'mono-minimal', swiss: 'editorial-swiss', clear: 'clear-infographic', doc: 'case-study'};
const [preset, out] = process.argv.slice(2);
if (!map[preset] || !out) { console.error('usage: node tools/new.mjs <mono|swiss|clear|doc> <out.html>'); process.exit(1); }

const css = readFileSync(join(T, 'tokens.css'), 'utf8')
  .replace(/\[data-preset=(\w+)\]\{[^}]*\}\n?/g, (b, p) => (p === preset ? b : '')); // keep only chosen preset
const html = readFileSync(join(T, map[preset] + '.html'), 'utf8')
  .replace(/<link rel="stylesheet" href="tokens.css">(<!--.*?-->)?/, `<style>\n${css}</style>`);
mkdirSync(dirname(out), {recursive: true});
writeFileSync(out, html);
console.log(`ok ${out} (${preset}) — edit only the DATA block, then: node tools/slop-lint.mjs ${out}`);
