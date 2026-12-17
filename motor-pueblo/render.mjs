// uso: node render.mjs <desde_frame> <hasta_frame> <dir> [w h] | node render.mjs still t1,t2,... dir
import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
import fs from 'fs';
const [,, a, b, dir, w = '1080', h = '1920'] = process.argv;
fs.mkdirSync(dir, { recursive: true });
const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const pg = await br.newPage({ viewport: { width: 400, height: 400 } });
pg.on('console', m => { if (m.type() === 'error') console.log('console:', m.text()); });
pg.on('pageerror', e => console.log('pageerror:', e.message));
await pg.goto(`http://localhost:8123/index.html?w=${w}&h=${h}`);
await pg.waitForFunction(() => window.READY || window.ERR, null, { timeout: 120000 });
const err = await pg.evaluate(() => window.ERR); if (err) { console.log(err); process.exit(1); }
const save = async (t, name) => { const d = await pg.evaluate(t => window.renderAt(t), t); fs.writeFileSync(`${dir}/${name}.jpg`, Buffer.from(d.split(',')[1], 'base64')); };
if (a === 'still') { for (const t of b.split(',').map(Number)) await save(t, 't' + t.toFixed(2).padStart(6, '0')); }
else if (a === 'info') { console.log(JSON.stringify(await pg.evaluate(() => ({ dur: window.DUR, shots: window.SHOTS, ev: window.soundEvents() })))); }
else { const t0 = Date.now(); for (let f = +a; f < +b; f++) { await save(f / 30, String(f).padStart(5, '0')); if (f % 100 === 0) console.log('f', f, ((Date.now() - t0) / 1000).toFixed(1)); } }
await br.close();
