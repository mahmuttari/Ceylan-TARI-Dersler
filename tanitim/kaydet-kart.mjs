// Hareketli kartı (HTML + CSS animasyonu) kaydeder: tanitim/klipler/<ad>.mp4. Sunucu: depo kökü http://127.0.0.1:8766
//   node tanitim/kaydet-kart.mjs giris 5
import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
import { mkdirSync, writeFileSync, rmSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
const KOK = new URL('.', import.meta.url).pathname;
const ad = process.argv[2], sure = +(process.argv[3] || 5);
const gec = KOK + 'klipler/kare-' + ad + '/'; rmSync(gec, { recursive: true, force: true }); mkdirSync(gec, { recursive: true });
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1.5 });
// animasyonlar kayıt başlayınca başlasın: önce duraklat, yazı tipi ve resimler yüklensin
await p.addInitScript(() => { document.documentElement.style.setProperty('--x', '0'); });
await p.goto(`http://127.0.0.1:8766/tanitim/kartlar/${ad}.html`, { waitUntil: 'networkidle' });
await p.evaluate(async () => { await document.fonts.ready; document.getAnimations().forEach(a => { a.pause(); a.currentTime = 0; }); });
const cdp = await p.context().newCDPSession(p); const kareler = [];
cdp.on('Page.screencastFrame', f => { writeFileSync(gec + String(kareler.length).padStart(5, '0') + '.jpg', Buffer.from(f.data, 'base64')); kareler.push(f.metadata.timestamp); cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}); });
await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 1920, maxHeight: 1080 });
await p.evaluate(() => { const d = document.createElement('div'); d.style.cssText = 'position:fixed;left:0;top:0;width:1px;height:1px;opacity:.01'; document.body.appendChild(d); let i = 0; setInterval(() => { d.style.background = (i++ % 2) ? '#000' : '#fff'; }, 30); document.getAnimations().forEach(a => a.play()); });
await p.waitForTimeout(sure * 1000); await cdp.send('Page.stopScreencast'); await p.waitForTimeout(200); await b.close();
let liste = ''; for (let i = 0; i < kareler.length; i++) { const d = (i + 1 < kareler.length ? kareler[i + 1] : kareler[0] + sure) - kareler[i]; liste += `file '${String(i).padStart(5, '0')}.jpg'\nduration ${Math.max(0.001, d).toFixed(4)}\n`; }
writeFileSync(gec + 'liste.txt', liste);
execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', gec + 'liste.txt', '-vf', 'scale=1920:1080:flags=lanczos,fps=30,format=yuv420p', '-t', String(sure), '-c:v', 'libx264', '-crf', '18', KOK + 'klipler/' + ad + '.mp4']);
rmSync(gec, { recursive: true, force: true }); console.log(ad, kareler.length, 'kare');
