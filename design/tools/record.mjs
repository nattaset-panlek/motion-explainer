#!/usr/bin/env node
// Record a sequence.html page to mp4, frame by frame (deterministic: never drops or freezes a frame).
// The page must expose window.DURATION (s) and async window.seek(t) (templates/sequence.html does).
//
//   npx -y -p playwright-core node tools/record.mjs project/sequence.html out.mp4 [--fps 60] [--w 1920 --h 1080] [--from 0 --to 12]
//
// Uses the installed Chrome or Edge (no browser download). Needs ffmpeg on PATH.
import { spawn } from 'node:child_process';
import { existsSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : d; };
const [input, out = 'out.mp4'] = args.filter((a, i) => !a.startsWith('--') && !(i > 0 && args[i - 1].startsWith('--')));
if (!input) { console.error('usage: record.mjs page.html out.mp4 [--fps 60] [--w 1920] [--h 1080] [--from s] [--to s]'); process.exit(1); }
const fps = +opt('fps', 60), W = +opt('w', 1920), H = +opt('h', 1080);

const { chromium } = await import('playwright-core');
const exe = ['C:/Program Files/Google/Chrome/Application/chrome.exe',
             'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
             '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
             '/usr/bin/google-chrome', '/usr/bin/chromium'].find(existsSync);
const browser = await chromium.launch({ executablePath: exe, args: ['--allow-file-access-from-files', '--autoplay-policy=no-user-gesture-required'] });
const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
const url = /^https?:/.test(input) ? input : pathToFileURL(resolve(input)).href;
await page.goto(url + (url.includes('?') ? '&' : '?') + 'export=1');
await page.evaluate(() => document.fonts.ready);
await page.waitForTimeout(500);                                   // let footage metadata load
const dur = await page.evaluate(() => window.DURATION);
const t0 = +opt('from', 0), t1 = +opt('to', dur), n = Math.round((t1 - t0) * fps);

const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-',
  '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '-preset', 'medium', out], { stdio: ['pipe', 'inherit', 'inherit'] });
for (let f = 0; f < n; f++) {
  await page.evaluate(t => window.seek(t), t0 + f / fps);
  ff.stdin.write(await page.screenshot({ type: 'png' }));
  if (f % fps === 0) process.stdout.write(`\r${(f / fps).toFixed(0)}s / ${(n / fps).toFixed(0)}s`);
}
ff.stdin.end();
await new Promise(r => ff.on('close', r));
await browser.close();
console.log(`\n${out}  ${n} frames @ ${fps} fps`);
