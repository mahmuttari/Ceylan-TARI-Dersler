// Oyun bölümlerinin alt köşesine konan saydam ad etiketleri: klipler/etiket-<id>.png (1920x1080)
import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
export const ETIKET = {
  anetil: ['🔤', 'ANETİL', 'Kelime ve cümle tanıma'], 'a-harfi': ['🔎', 'A Harfi Avı', 'Harf bulma'],
  'n-harfi': ['🐠', 'N Harfi Akvaryumu', 'Harf bulma'], hece: ['🎩', 'Sihirbazın Şapkası', 'Hece okuma'],
  balon: ['🎈', 'Sayıyı Vur!', "1'den 20'ye sayılar"], 'hece-balon': ['🤠', 'Hece Balonları', 'Hece ve cümle'],
};
const KOK = new URL('.', import.meta.url).pathname;
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1.5 });
for (const [id, [em, ad, alt]] of Object.entries(ETIKET)) {
  await p.setContent(`<html><head><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Nunito:wght@800;900&display=swap"></head>
  <body style="margin:0;background:transparent;width:1280px;height:720px;position:relative;font-family:Nunito,Arial,sans-serif">
  <div style="position:absolute;right:26px;bottom:26px;display:flex;align-items:center;gap:14px;background:#ffffffee;border-radius:26px;padding:10px 26px 10px 14px;box-shadow:0 8px 24px #1e293b33;border:3px solid #fff">
   <div style="font-size:46px;width:66px;height:66px;border-radius:20px;background:linear-gradient(135deg,#eef2ff,#fce7f3);display:flex;align-items:center;justify-content:center">${em}</div>
   <div><div style="font-size:34px;font-weight:900;color:#312e81;line-height:1.05">${ad}</div><div style="font-size:20px;font-weight:800;color:#db2777">${alt}</div></div>
  </div></body></html>`, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: KOK + `klipler/etiket-${id}.png`, omitBackground: true });
}
await b.close(); console.log('etiketler tamam');
