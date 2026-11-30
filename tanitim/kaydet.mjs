// Bir oyunu senaryosuyla oynatıp ekranını kaydeder: tanitim/klipler/<id>.mp4 (1920x1080, 30 kare/sn, sessiz).
// Görüntü: Chrome DevTools "screencast" (her çizilen kare JPEG olarak, zaman damgasıyla) -> ffmpeg ile sabit 30 kare/sn.
//   node tanitim/kaydet.mjs <id> [saniye]      (site http://127.0.0.1:8765 üzerinden sunulmalı)
import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
import { mkdirSync, writeFileSync, rmSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { SENARYO } from './senaryolar.mjs';

const KOK = new URL('.', import.meta.url).pathname;
const id = process.argv[2], sure = +(process.argv[3] || 10);
const sen = SENARYO[id]; if (!sen) throw new Error('senaryo yok: ' + id);
const gec = KOK + 'klipler/kare-' + id + '/'; rmSync(gec, { recursive: true, force: true }); mkdirSync(gec, { recursive: true });

const b = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] });
const p = await b.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1.5 });
const hata = []; p.on('pageerror', e => hata.push(e.message));
await p.goto('http://127.0.0.1:8765/' + (sen.adres || `oyunlar/${id}.html`));
await p.waitForTimeout(1200);
if (sen.hazirla) await sen.hazirla(p);              // kayda girmeyen hazırlık (başlat düğmesi vb.)
// Oyunun çaldığı kayıtlı sesleri (playSound çağrıları) duvar saatiyle yaz; ses kapalı olsa da çağrı kaydedilir
if (sen.sesKaydi) await p.evaluate(() => { window.__sesler = []; const asil = window.playSound;
  window.playSound = function (ad, r) { window.__sesler.push([Date.now() / 1000, ad]); return asil.apply(this, arguments); }; });

const cdp = await p.context().newCDPSession(p);
const kareler = [];
cdp.on('Page.screencastFrame', async f => {
  const n = kareler.length; writeFileSync(gec + String(n).padStart(5, '0') + '.jpg', Buffer.from(f.data, 'base64'));
  kareler.push(f.metadata.timestamp); cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {});
});
await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 1920, maxHeight: 1080, everyNthFrame: 1 });
// sayfa hareketsizken de kare gelsin diye görünmez bir öğe sürekli değişir
await p.evaluate(() => { const d = document.createElement('div'); d.style.cssText = 'position:fixed;left:0;top:0;width:1px;height:1px;opacity:.01;pointer-events:none;z-index:99999'; document.body.appendChild(d); let i = 0; setInterval(() => { d.style.background = (i++ % 2) ? '#000' : '#fff'; }, 30); });
const t0 = Date.now();
await Promise.race([sen.oyna(p, sure * 1000), new Promise(r => setTimeout(r, sure * 1000 + 3000))]);
const kalan = sure * 1000 - (Date.now() - t0); if (kalan > 0) await p.waitForTimeout(kalan);
await cdp.send('Page.stopScreencast'); await p.waitForTimeout(300);
const sesler = sen.sesKaydi ? await p.evaluate(() => window.__sesler) : null;
await b.close();

// ffmpeg concat: her kare kendi süresiyle -> sabit 30 kare/sn, tam "sure" saniye
const bas = kareler[0]; let liste = '';
for (let i = 0; i < kareler.length; i++) {
  const d = (i + 1 < kareler.length ? kareler[i + 1] : bas + sure) - kareler[i];
  liste += `file '${String(i).padStart(5, '0')}.jpg'\nduration ${Math.max(0.001, d).toFixed(4)}\n`;
}
writeFileSync(gec + 'liste.txt', liste);
const cikis = KOK + 'klipler/' + id + '.mp4';
execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', gec + 'liste.txt', '-vf', 'scale=1920:1080:flags=lanczos,fps=30,format=yuv420p',
  '-t', String(sure), '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', cikis]);
if (sesler) writeFileSync(KOK + 'klipler/' + id + '.sesler.json', JSON.stringify(sesler.map(([t, ad]) => [+(t - kareler[0]).toFixed(3), ad]).filter(([t]) => t >= 0 && t < sure)));
rmSync(gec, { recursive: true, force: true });
console.log(`${id}: ${kareler.length} kare (${(kareler.length / sure).toFixed(1)}/sn) -> ${cikis}; hata: ${hata.length ? hata.join(' | ') : 'yok'}`);
