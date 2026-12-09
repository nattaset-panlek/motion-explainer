#!/usr/bin/env node
// Anti-slop linter: terse, one line per problem, exit 1 on FAIL. Cheap to run, cheap to read.
// Usage: node tools/slop-lint.mjs <file.html|.css|.svg> [...]
import {readFileSync} from 'node:fs';

let failed = 0;
for (const f of process.argv.slice(2)) {
  const src = readFileSync(f, 'utf8');
  const out = [];
  // Per-file sanctioned exceptions: <!-- slop-lint fonts=3 allow=gradient,infinite -->
  const dir = src.match(/slop-lint\s+([^>]*?)-->/)?.[1] || '';
  const maxFonts = +(dir.match(/fonts=(\d)/)?.[1] || 2);
  const extraColors = +(dir.match(/colors=(\d+)/)?.[1] || 0);
  const allow = new Set((dir.match(/allow=([\w,]+)/)?.[1] || '').split(','));
  const add = (lvl, msg) => { out.push(`${lvl} ${msg}`); if (lvl === 'FAIL') failed++; };

  // Fonts: ≤2 families (rule: two fonts that pair)
  const fams = new Set();
  for (const m of src.matchAll(/family=([^&:"']+)/g)) fams.add(m[1].replace(/\+/g, ' '));
  for (const m of src.matchAll(/font-family\s*:\s*["']?([^,;"']+)/g)) fams.add(m[1].trim());
  if (fams.size > maxFonts) add('FAIL', `fonts ${fams.size}>${maxFonts}: ${[...fams].join(', ')}`);

  // Colors: ≤ ~5 distinct hex (ground, ink, accent, mute, +1)
  const hex = new Set([...src.matchAll(/#([0-9a-f]{6}|[0-9a-f]{3})\b/gi)].map(m => m[1].toLowerCase()));
  if (hex.size > 7 + extraColors) add('WARN', `colors ${hex.size} distinct hex — preset allows 3 (+mute/highlight)`);

  // Purple/blue AI gradients, glass, glow
  const grads = [...src.matchAll(/(?<!repeating-)(linear|radial|conic)-gradient\(/g)];
  if (grads.length && !allow.has('gradient')) add('WARN', `${grads.length} gradient(s) — flat fills preferred`);
  if (/#(7c3aed|8b5cf6|a855f7|6366f1|9333ea)|purple|violet/i.test(src)) add('FAIL', 'purple/violet "AI" palette');
  if (/backdrop-filter/.test(src)) add('FAIL', 'glassmorphism (backdrop-filter)');
  if (/(box|text)-shadow:[^;]*0 0 \d{2,}px/.test(src)) add('WARN', 'glow shadow');

  // Emoji icons
  const emoji = src.match(/\p{Extended_Pictographic}/gu);
  if (emoji) add('FAIL', `emoji used as icons/decoration: ${[...new Set(emoji)].slice(0, 6).join(' ')}`);

  // AI-typical glyphs in visible text (see references/ai-glyphs.md); <style>/<script> and comments skipped
  const visible = src.replace(/<style[\s\S]*?<\/style>|<script[\s\S]*?<\/script>|<!--[\s\S]*?-->/g, '');
  const glyphs = visible.match(/[—–…“”‘’  ​­−→←↔↳✓✗•·≈]/g);
  if (glyphs) add('FAIL', `AI-typical glyphs in text: ${[...new Set(glyphs)].map(c => 'U+' + c.codePointAt(0).toString(16).toUpperCase().padStart(4, '0')).join(' ')} (use ASCII / rewrite)`);

  // Motion: one vocabulary (≤2 keyframes), no infinite decorative loops, reduced-motion present
  const kf = [...src.matchAll(/@keyframes\s+([\w-]+)/g)].map(m => m[1]);
  if (new Set(kf).size > 3) add('WARN', `${new Set(kf).size} keyframes — one animation style (max two)`);
  if (/infinite/.test(src) && !allow.has('infinite')) add('WARN', 'infinite animation — only for genuinely live data');
  if (kf.length && !/prefers-reduced-motion/.test(src)) add('FAIL', 'animations without prefers-reduced-motion');
  if (/bounce|elastic/i.test(src)) add('WARN', 'bounce/elastic easing — never bounce text');

  // Copy density: walls of text
  const words = src.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>|<[^>]+>/g, ' ').split(/\s+/).filter(Boolean).length;
  const paras = [...src.matchAll(/<p[^>]*>([^<]{400,})/g)];
  if (paras.length) add('WARN', `${paras.length} paragraph(s) >400 chars — wall of text`);

  // Filler phrases
  const filler = src.match(/\b(unlock|elevate|seamless|empower|revolutioni[sz]e|supercharge|game-?changer|cutting-edge)\b/gi);
  if (filler) add('WARN', `filler copy: ${[...new Set(filler.map(s => s.toLowerCase()))].join(', ')}`);

  if (/lorem ipsum/i.test(src)) add('FAIL', 'lorem ipsum left in');
  if (/<img(?![^>]*alt=)/i.test(src)) add('WARN', 'img without alt');

  console.log(`${f}: ${out.length ? '' : 'PASS'} (fonts ${fams.size}, colors ${hex.size}, ~${words} words)`);
  for (const l of out) console.log('  ' + l);
}
process.exit(failed ? 1 : 0);
