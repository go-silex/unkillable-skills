// Check a page the way a visitor would, before showing it to the user.
// Needs Node 22+ and a Chrome-family browser (Chrome, Chromium, Edge, Brave). No npm install.
//
//   node check.mjs <index.html or URL> [out-folder] [--write-og]
//     --write-og: also save the Open Graph candidate to the page's og:image path
//     (a local .png path such as assets/og.png). Use it on the first and last run.
//     First screens and every section on desktop (1440) and phone (390), the
//     first screen with JavaScript off (desktop and phone) and with reduced
//     motion, an Open Graph candidate (1200 x 630), and a report: script
//     errors, layout wider than the screen (with likely culprits), broken or
//     heavy images, low-contrast text, page weight, missing head tags, and the
//     [to fill] texts and #todo links left to confirm. Exit code 1 if problems.
//
//   node check.mjs shoot <file or URL> [--width 1440] [--height 900]
//        [--selector "<css>"] [--js "<code run before the shot>"] [--wait 1500]
//        [--nojs] [--reduce] [--out shot.png]
//     One screenshot, for the core visual alone or the signature in a given
//     state. With --selector, only that element (full height).
//
// The page gets 2 seconds after load before screenshots: intro animations must be done by then.
import { spawn, spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, writeFileSync, statSync, rmSync, copyFileSync } from 'node:fs';
import { resolve, dirname, join } from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';
import { tmpdir } from 'node:os';

const argv = process.argv.slice(2);
const mode = argv[0] === 'shoot' ? 'shoot' : 'check';
if (mode === 'shoot') argv.shift();
const opt = (name, def) => { const i = argv.indexOf('--' + name); if (i < 0) return def; const v = argv[i + 1]; argv.splice(i, 2); return v; };
const flag = name => { const i = argv.indexOf('--' + name); if (i < 0) return false; argv.splice(i, 1); return true; };
const S = { width: +opt('width', 1440), height: +opt('height', 0), selector: opt('selector', null), js: opt('js', null), wait: +opt('wait', 2000), nojs: flag('nojs'), reduce: flag('reduce'), out: opt('out', null), writeOg: flag('write-og') };
if (!S.height) S.height = S.width < 768 ? 844 : 900;
const [target, outArg] = argv;
if (!target) { console.error('Usage: node check.mjs <index.html or URL> [out-folder]\n       node check.mjs shoot <file or URL> [--width W] [--selector CSS] [--js CODE] [--nojs] [--out file.png]'); process.exit(2); }
const url = /^https?:|^file:/.test(target) ? target : pathToFileURL(resolve(target)).href;
const localFile = url.startsWith('file:') ? fileURLToPath(url) : null;

const candidates = [
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/Applications/Chromium.app/Contents/MacOS/Chromium',
  '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
  '/Applications/Brave Browser.app/Contents/MacOS/Brave Browser',
  '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/usr/bin/microsoft-edge',
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
];
const browser = process.env.CHROME_PATH || candidates.find(p => existsSync(p));
if (!browser) { console.error('No Chrome, Chromium, Edge or Brave found. Set CHROME_PATH, or check the page by hand.'); process.exit(3); }

const port = 9300 + Math.floor(Math.random() * 600);
const profile = join(tmpdir(), 'site-check-' + port);
const proc = spawn(browser, ['--headless=new', '--disable-gpu', '--hide-scrollbars', `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms));
let tabs;
for (let i = 0; i < 60 && !tabs; i++) { try { tabs = await (await fetch(`http://127.0.0.1:${port}/json`)).json(); } catch { await sleep(250); } }
if (!tabs) { console.error('Browser did not start.'); proc.kill(); process.exit(3); }
const ws = new WebSocket(tabs.find(t => t.type === 'page').webSocketDebuggerUrl);
await new Promise(r => ws.onopen = r);
let id = 0; const pending = new Map(); let errors = [];
ws.onmessage = e => {
  const m = JSON.parse(e.data);
  if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
  if (m.method === 'Runtime.exceptionThrown') errors.push((m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text).split('\n')[0]);
  if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push(m.params.args.map(a => a.value ?? a.description).join(' '));
  if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') errors.push(m.params.entry.text + (m.params.entry.url ? ' ' + m.params.entry.url : ''));
};
const send = (method, params = {}) => new Promise(r => { const i = ++id; pending.set(i, r); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async expr => { const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true }); if (r.result?.exceptionDetails) throw new Error(r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text); return r.result?.result?.value; };
const shotTo = async (file, clip, scale = 1) => {
  const r = await send('Page.captureScreenshot', { format: 'png', clip: { ...clip, scale }, captureBeyondViewport: true });
  if (r.result?.data) writeFileSync(file, Buffer.from(r.result.data, 'base64'));
};
const open = async (width, height, mobile, { nojs = false, reduce = false, wait = 2000 } = {}) => {
  await send('Emulation.setScriptExecutionDisabled', { value: nojs });
  await send('Emulation.setEmulatedMedia', { features: reduce ? [{ name: 'prefers-reduced-motion', value: 'reduce' }] : [] });
  await send('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile });
  await send('Page.navigate', { url }); await sleep(wait);
  await ev('document.fonts ? document.fonts.ready.then(() => 1) : 1');
};
const done = code => { ws.close(); proc.kill(); try { rmSync(profile, { recursive: true, force: true }); } catch {} process.exit(code); };
await send('Runtime.enable'); await send('Log.enable'); await send('Page.enable');

if (mode === 'shoot') {
  const out = resolve(S.out || `shot-${S.width}.png`);
  mkdirSync(dirname(out), { recursive: true });
  await open(S.width, S.height, S.width < 768, { nojs: S.nojs, reduce: S.reduce, wait: S.wait });
  if (!S.nojs) await ev("document.documentElement.style.scrollBehavior = 'auto'");
  if (S.js) { try { await ev(`(async () => { ${S.js} })()`); } catch (e) { console.error('Your --js failed: ' + e.message.split('\n')[0]); } await sleep(700); }
  const clip = S.selector
    ? await ev(`(() => { const el = document.querySelector(${JSON.stringify(S.selector)}); if (!el) return null; el.scrollIntoView(); const r = el.getBoundingClientRect(); return { x: Math.max(0, r.left), y: r.top + scrollY, width: Math.min(r.width, innerWidth), height: Math.max(1, r.height) }; })()`)
    : { x: 0, y: 0, width: S.width, height: S.height };
  if (!clip) { console.error('Selector not found: ' + S.selector); done(1); }
  await sleep(300); await shotTo(out, clip);
  const vw = await ev('innerWidth');
  console.log(`Saved ${out}` + (vw > S.width ? `\nWarning: the layout is ${vw}px wide on a ${S.width}px screen.` : ''));
  if (errors.length) console.log('Script errors:\n- ' + errors.join('\n- '));
  done(errors.length ? 1 : 0);
}

const out = resolve(outArg || join(localFile ? dirname(localFile) : '.', '_check'));
mkdirSync(out, { recursive: true });
const SECTIONS = `[...new Set([...document.querySelectorAll('body > header, main > section, main > header, main > footer, body > section, body > footer')])]`;
const AUDIT = `(() => {
  const vw = Math.min(innerWidth, __EXPECTED__), eps = 0.5;
  const clippedBy = el => { for (let p = el.parentElement; p && p !== document.body && p !== document.documentElement; p = p.parentElement) { if (getComputedStyle(p).overflowX !== 'visible') return p; } return null; };
  const name = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\\s+/).join('.') : '');
  const all = [...document.querySelectorAll('body *')];
  const over = all.filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.right > vw + eps || r.left < -eps); });
  const outer = list => list.filter((e, _, l) => !l.some(o => o !== e && o.contains(e)));
  const wide = outer(over.filter(e => !clippedBy(e))).slice(0, 8).map(e => name(e) + ' "' + e.textContent.trim().slice(0, 40) + '"');
  const clipped = outer(over.filter(e => clippedBy(e))).slice(0, 6).map(e => name(e) + ' (clipped by ' + name(clippedBy(e)) + ')');
  const pseudo = [];
  for (const e of all) for (const p of ['::before', '::after']) {
    const cs = getComputedStyle(e, p);
    if (cs.content === 'none' || cs.content === 'normal') continue;
    const w = parseFloat(cs.width); if ((cs.position === 'absolute' || cs.position === 'fixed') && w > vw) pseudo.push(name(e) + p + ' is ' + Math.round(w) + 'px wide');
  }
  const shown = i => i.getClientRects().length > 0 && getComputedStyle(i).visibility !== 'hidden';
  const imgs = [...document.images].filter(i => shown(i) && (!i.complete || !i.naturalWidth)).map(i => i.getAttribute('src'));
  return { pageWidth: document.documentElement.scrollWidth, viewport: innerWidth, expected: __EXPECTED__, sections: ${SECTIONS}.length, tooWide: wide, clippedWide: clipped, widePseudo: pseudo.slice(0, 6), brokenImages: imgs };
})()`;
const CONTRAST = `(() => {
  const parse = c => { const m = c && c.match(/rgba?\\(([^)]+)\\)/); if (!m) return null; const p = m[1].split(/[\\s,\\/]+/).filter(Boolean).map(Number); return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 }; };
  const blend = (top, under) => ({ r: top.r * top.a + under.r * (1 - top.a), g: top.g * top.a + under.g * (1 - top.a), b: top.b * top.a + under.b * (1 - top.a), a: 1 });
  const lum = ({ r, g, b }) => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return .2126 * f(r) + .7152 * f(g) + .0722 * f(b); };
  const background = el => {
    const stack = [];
    for (let e = el; e; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.backgroundImage !== 'none' && e !== document.documentElement && e !== document.body) return null;
      const c = parse(cs.backgroundColor); if (c && c.a > 0) { stack.push(c); if (c.a >= 1) break; }
    }
    let base = { r: 255, g: 255, b: 255, a: 1 };
    for (let i = stack.length - 1; i >= 0; i--) base = blend(stack[i], base);
    return base;
  };
  const bad = [];
  const seen = new Set();
  for (const el of document.querySelectorAll('body *')) {
    if (el.closest('svg, canvas, [aria-hidden="true"]')) continue;
    const own = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 1);
    if (!own) continue;
    const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue;
    const cs = getComputedStyle(el); if (cs.visibility === 'hidden' || +cs.opacity === 0) continue;
    const bg = background(el); if (!bg) continue;
    let fg = parse(cs.color); if (!fg) continue; fg = blend(fg, bg);
    const L1 = lum(fg), L2 = lum(bg), ratio = (Math.max(L1, L2) + .05) / (Math.min(L1, L2) + .05);
    const size = parseFloat(cs.fontSize), boldish = +cs.fontWeight >= 600;
    const need = size >= 24 || (size >= 18.66 && boldish) ? 3 : 4.5;
    if (ratio < need) { const t = el.textContent.trim().slice(0, 36); if (!seen.has(t)) { seen.add(t); bad.push(ratio.toFixed(2) + ':1 (needs ' + need + ') "' + t + '"'); } }
  }
  return bad.slice(0, 10);
})()`;

const report = { url, screens: {}, errors: [] };
for (const [label, width, height, mobile] of [['desktop', 1440, 900, false], ['phone', 390, 844, true]]) {
  errors = [];
  await open(width, height, mobile);
  await shotTo(join(out, `${label}-00-first-screen.png`), { x: 0, y: 0, width, height });
  if (label === 'desktop') await shotTo(join(out, 'og-candidate.png'), { x: 0, y: 0, width: 1440, height: 756 }, 1200 / 1440);
  const count = await ev(`${SECTIONS}.length`);
  for (let i = 0; i < count; i++) {
    await ev(`${SECTIONS}[${i}].scrollIntoView()`); await sleep(450);
    const box = await ev(`(() => { const r = ${SECTIONS}[${i}].getBoundingClientRect(); return { x: 0, y: r.top + scrollY, width: innerWidth, height: Math.max(1, Math.min(r.height, 3000)) }; })()`);
    await shotTo(join(out, `${label}-${String(i + 1).padStart(2, '0')}.png`), box);
  }
  report.screens[label] = await ev(AUDIT.replaceAll('__EXPECTED__', String(width)));
  report.screens[label].lowContrast = await ev(CONTRAST);
  report.errors.push(...errors.map(e => `[${label}] ${e}`));
}

await open(1440, 900, false, { reduce: true });
const fullH = async () => Math.min(16000, await ev('document.documentElement.scrollHeight'));
await shotTo(join(out, 'reduced-motion-full-page.png'), { x: 0, y: 0, width: 1440, height: await fullH() });
report.page = await ev(`(() => {
  const html = document.documentElement.outerHTML;
  const meta = n => document.querySelector('meta[name="' + n + '"], meta[property="' + n + '"]')?.content || null;
  const words = el => { const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); const out = []; for (let t; (t = w.nextNode());) out.push(t.textContent); return out.join(' '); };
  const ctx = node => { let e = node.nodeType === 3 ? node.parentElement : node; while (e && e.parentElement && e.textContent.trim().length < 50) e = e.parentElement; return (e ? words(e) : '').replace(/\\s+/g, ' ').trim().slice(0, 70); };
  const todo = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n; (n = walker.nextNode());) for (const m of n.textContent.matchAll(/\\[(?:to[\\s\\u00a0\\u202f]fill|à[\\s\\u00a0\\u202f]compléter|a[\\s\\u00a0\\u202f]completer)[^\\]]*\\]/gi)) todo.push(m[0] + (m[0].length < 16 ? '  (in: "' + ctx(n) + '")' : ''));
  const links = [...document.querySelectorAll('a[href^="#todo"], [data-todo]')].map(a => (a.dataset.todo || a.getAttribute('href')) + ' (link "' + a.textContent.trim().slice(0, 30) + '")');
  return {
    lang: document.documentElement.lang || null, title: document.title || null,
    description: meta('description'), ogImage: meta('og:image'), robots: meta('robots'),
    imagesWithoutAlt: [...document.images].filter(i => !i.hasAttribute('alt')).map(i => i.getAttribute('src')),
    leftoverTemplate: (html.match(/\\{\\{[^}]*\\}\\}/g) || []).slice(0, 5),
    toConfirm: [...new Set(todo)], todoLinks: [...new Set(links)],
    imageFiles: [...new Set([...document.querySelectorAll('img[src]')].map(i => i.src).concat(meta('og:image') ? [new URL(meta('og:image'), location.href).href] : []))],
  };
})()`);
for (const [label, width, height, mobile] of [['desktop', 1440, 900, false], ['phone', 390, 844, true]]) {
  await open(width, height, mobile, { nojs: true, wait: 1500 });
  await shotTo(join(out, `${label}-no-javascript-full-page.png`), { x: 0, y: 0, width, height: Math.min(16000, await ev('document.documentElement.scrollHeight')) });
  if (label === 'desktop') report.noJavascriptTextLength = await ev('document.body.innerText.length');
}

if (S.writeOg && localFile && report.page.ogImage && !/^https?:/.test(report.page.ogImage)) {
  const dest = resolve(dirname(localFile), report.page.ogImage);
  mkdirSync(dirname(dest), { recursive: true });
  if (/\.png$/i.test(dest)) { copyFileSync(join(out, 'og-candidate.png'), dest); report.ogWritten = dest; }
  else if (/\.jpe?g$/i.test(dest)) {
    const sips = spawnSync('sips', ['-s', 'format', 'jpeg', '-s', 'formatOptions', '80', join(out, 'og-candidate.png'), '--out', dest]);
    if (sips.status === 0) report.ogWritten = dest; else report.ogNote = 'could not write a JPEG here (no sips): point og:image to assets/og.png instead';
  }
}
report.heavyImages = report.page.imageFiles.filter(u => u.startsWith('file:')).map(u => { try { return [u, statSync(fileURLToPath(u)).size]; } catch { return [u, -1]; } })
  .filter(([u, s]) => s < 0 || s > (/\/og\.(png|jpe?g)$/i.test(u) ? 1024 : 300) * 1024).map(([u, s]) => s < 0 ? `${u.split('/').pop()}: missing` : `${u.split('/').pop()}: ${Math.round(s / 1024)} KB`);
delete report.page.imageFiles;
if (localFile) report.htmlKB = Math.round(statSync(localFile).size / 1024);
writeFileSync(join(out, 'report.json'), JSON.stringify(report, null, 1));

const problems = [];
if (report.errors.length) problems.push(`${report.errors.length} script error(s): ${[...new Set(report.errors)].slice(0, 4).join(' | ')}`);
for (const [k, s] of Object.entries(report.screens)) {
  if (s.viewport > s.expected || s.pageWidth > s.viewport) {
    const hints = [...s.tooWide, ...s.widePseudo, ...s.clippedWide];
    problems.push(`${k}: the layout is ${Math.max(s.viewport, s.pageWidth)}px wide on a ${s.expected}px screen. ` + (hints.length ? 'Likely culprits: ' + hints.join(' | ') : 'No element found: look for ::before/::after decorations, absolutely positioned glows, grid or flex children without min-width:0, long unbroken lines.'));
  } else if (s.tooWide.length) problems.push(`${k}: wider than the screen: ${s.tooWide.join(' | ')}`);
  if (s.brokenImages.length) problems.push(`${k}: images not loaded: ${s.brokenImages.join(', ')}`);
  if (s.lowContrast.length) problems.push(`${k}: low contrast: ${s.lowContrast.join(' | ')}`);
}
const p = report.page;
if (!p.lang) problems.push('missing <html lang>');
if (!p.title) problems.push('missing <title>');
if (!p.description) problems.push('missing meta description');
if (!p.ogImage) problems.push('missing og:image: point it to assets/og.png and run with --write-og');
if (p.imagesWithoutAlt.length) problems.push('images without alt: ' + p.imagesWithoutAlt.join(', '));
if (p.leftoverTemplate.length) problems.push('template placeholders left: ' + p.leftoverTemplate.join(', '));
if (report.heavyImages.length) problems.push('images to check (over 300 KB, og image over 1 MB, or missing): ' + report.heavyImages.join(', ') + (report.heavyImages.some(h => /og\.(png|jpg)/.test(h) && /missing/.test(h)) ? ' (og image: run with --write-og)' : ''));
if (report.htmlKB > 400) problems.push(`index.html weighs ${report.htmlKB} KB: move big inline SVG or data to files, or lower the dot count`);
if (report.noJavascriptTextLength < 200) problems.push('almost no text without JavaScript');
if (!report.screens.desktop.sections) problems.push('no section found: use <header>, <main> with direct <section> children, and <footer>, so each section gets its screenshot');

console.log(`Screenshots and report.json in ${out}`);
if (report.ogWritten) console.log(`Open Graph image written to ${report.ogWritten}`);
if (report.ogNote) console.log('Open Graph: ' + report.ogNote);
console.log(problems.length ? 'Problems:\n- ' + problems.join('\n- ') : 'No problem found by the script. Now look at every screenshot.');
if (p.toConfirm.length || p.todoLinks.length) console.log('To confirm with the user:\n- ' + [...p.toConfirm, ...p.todoLinks].join('\n- '));
if (p.ogImage && !/^https?:/.test(p.ogImage)) console.log('Note: og:image is relative; make it absolute once the domain is known.');
if (p.robots && /noindex/.test(p.robots)) console.log('Note: the page is noindex (fine until the user says it is public).');
done(problems.length ? 1 : 0);
