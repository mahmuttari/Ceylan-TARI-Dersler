// Yerel uçtan uca sınama: wrangler dev'i boş bir KV ile başlatır, sahte bir Resend sunucusu açar,
// statik dosyaları ve öğretmen paneli API'sinin tamamını (giriş kodu, doğrulama, yönetim) dener.
// Kullanım (ceylanogretmen-site klasöründen): node araclar/api-sina.mjs     (~70 sn; 60 sn kod bekleme süresi denenir)
import { spawn } from 'node:child_process';
import { createServer } from 'node:http';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const KLASOR = join(dirname(fileURLToPath(import.meta.url)), '..');
const PORT = 8799, RESEND_PORT = 8798, BASE = `http://127.0.0.1:${PORT}`;
const WRANGLER = 'wrangler@4.152.0';

let gecen = 0, kalan = 0;
const sina = (ad, kosul, ayrinti = '') => {
  if (kosul) { gecen++; console.log('  ✓', ad); }
  else { kalan++; console.log('  ✗', ad, ayrinti); }
};

// --- sahte Resend: gelen e-postaları toplar ---
const epostalar = [];
const resend = createServer((req, res) => {
  let g = ''; req.on('data', c => g += c); req.on('end', () => {
    epostalar.push({ yetki: req.headers.authorization, govde: JSON.parse(g || '{}') });
    res.writeHead(200, { 'content-type': 'application/json' }); res.end('{"id":"sahte"}');
  });
});
await new Promise(r => resend.listen(RESEND_PORT, '127.0.0.1', r));

// --- wrangler dev ---
const kalici = mkdtempSync(join(tmpdir(), 'ceylan-kv-'));
const degiskenler = {
  OTURUM_SIRRI: 'yerel-sinama-sirri', ADMIN_EMAIL: 'ogretmen@example.com', MAIL_FROM: 'Panel <panel@example.com>',
  RESEND_API_KEY: 'sahte-anahtar', RESEND_URL: `http://127.0.0.1:${RESEND_PORT}/emails`,
};
const argv = ['--yes', WRANGLER, 'dev', '--port', String(PORT), '--ip', '127.0.0.1', '--persist-to', kalici, '--show-interactive-dev-session=false',
  ...Object.entries(degiskenler).flatMap(([k, v]) => ['--var', `${k}:${v}`])];
// Windows'ta npx bir .cmd betiğidir ve kabuksuz başlatılamaz; npm'in npx-cli.js'i node ile doğrudan çalıştırılır.
const [komut, onEk] = process.platform === 'win32'
  ? [process.execPath, [join(dirname(process.execPath), 'node_modules', 'npm', 'bin', 'npx-cli.js')]] : ['npx', []];
const wr = spawn(komut, [...onEk, ...argv], { cwd: KLASOR, env: { ...process.env, NO_PROXY: '127.0.0.1,localhost', no_proxy: '127.0.0.1,localhost' } });
let gunluk = ''; wr.stdout.on('data', d => gunluk += d); wr.stderr.on('data', d => gunluk += d);

const bitir = (kod) => { wr.kill('SIGTERM'); resend.close(); try { rmSync(kalici, { recursive: true, force: true, maxRetries: 5, retryDelay: 400 }); } catch { /* Windows: wrangler dosyayı hâlâ tutuyorsa geçici klasör kalır */ } process.exit(kod); };
const bekle = (ms) => new Promise(r => setTimeout(r, ms));
for (let i = 0; ; i++) {
  try { const r = await fetch(BASE + '/robots.txt'); if (r.status) break; } catch {}
  if (i > 120) { console.error('wrangler dev açılmadı:\n' + gunluk.slice(-3000)); bitir(2); }
  await bekle(1000);
}

const al = (yol, opt = {}) => fetch(BASE + yol, { redirect: 'manual', ...opt });
const gonder = (yol, veri, cerez) => al(yol, { method: 'POST', headers: { 'content-type': 'application/json', ...(cerez ? { cookie: cerez } : {}) }, body: JSON.stringify(veri) });
const jsonAl = async (r) => { try { return await r.json(); } catch { return null; } };

console.log('Statik dosyalar');
let r = await al('/'); let t = await r.text();
sina('/ → 200 ve ana sayfa', r.status === 200 && t.includes('/api/ayarlar'), r.status);
sina('statik dosyalarda HSTS başlığı (Netlify ile aynı)', r.headers.get('strict-transport-security') === 'max-age=31536000', r.headers.get('strict-transport-security'));
for (const y of ['/oyun/sihirbazin-sapkasi/', '/yonetim/', '/robots.txt', '/sitemap.xml', '/site.webmanifest', '/favicon.ico', '/gorsel/og-site.jpg', '/simge/ogretmen-192.png', '/oyunlar.json']) {
  r = await al(y); sina(`${y} → 200`, r.status === 200, r.status); await r.arrayBuffer();
}
r = await al('/oyun/sihirbazin-sapkasi');
sina('/oyun/sihirbazin-sapkasi → sonuna / eklenerek yönlenir', [301, 307, 308].includes(r.status) && r.headers.get('location')?.endsWith('/oyun/sihirbazin-sapkasi/'), `${r.status} ${r.headers.get('location')}`);
r = await fetch(BASE + '/oyunlar/hece.html');
sina('/oyunlar/hece.html (çerçevenin yüklediği adres) → sonunda 200 oyun dosyası', r.status === 200 && (await r.text()).length > 100000, r.status);
for (const y of ['/_headers', '/worker/index.mjs', '/worker/ortak.mjs', '/wrangler.jsonc', '/package.json', '/README.md', '/netlify/ortak.mjs', '/netlify.toml', '/kaynak/kartlar/kart-hece.png', '/araclar/site-derle.py', '/.assetsignore']) {
  r = await al(y); sina(`${y} yayında değil (404)`, r.status === 404, r.status); await r.arrayBuffer();
}

console.log('Herkese açık API');
r = await al('/api/ayarlar'); let j = await jsonAl(r);
sina('GET /api/ayarlar → 200, tüm oyunlar açık, duyuru yok', r.status === 200 && j && Object.values(j.oyunlar).length === 6 && Object.values(j.oyunlar).every(Boolean) && j.duyurular.length === 0, JSON.stringify(j));
sina('/api/ayarlar önbelleğe alınmaz', r.headers.get('cache-control') === 'no-store');
r = await al('/api/bilinmeyen'); sina('bilinmeyen /api/ yolu → 404 JSON', r.status === 404 && (await jsonAl(r))?.hata);
r = await al('/api/yonetim'); sina('GET /api/yonetim oturumsuz → 401', r.status === 401);
r = await al('/api/giris/kod'); sina('GET /api/giris/kod → 405', r.status === 405);

console.log('Giriş: kod, deneme sınırı, bekleme süresi');
r = await gonder('/api/giris/dogrula', { kod: '123456' }); sina('kod istenmeden doğrulama → 400', r.status === 400);
r = await gonder('/api/giris/dogrula', { kod: '12' }); sina('6 haneden kısa kod → 400', r.status === 400);
r = await gonder('/api/giris/kod', {}); j = await jsonAl(r);
const ilk = epostalar.at(-1);
sina('kod isteği → 200, adres maskeli', r.status === 200 && j?.ok && j.adres === 'og******@example.com', JSON.stringify(j));
sina('Resend\'e doğru istek (anahtar, alıcı, gönderen)', ilk && ilk.yetki === 'Bearer sahte-anahtar' && ilk.govde.to?.[0] === 'ogretmen@example.com' && ilk.govde.from === degiskenler.MAIL_FROM);
const kod1 = ilk?.govde.subject.match(/(\d{6})/)?.[1];
sina('e-postada 6 haneli kod var', !!kod1);
r = await gonder('/api/giris/kod', {}); j = await jsonAl(r);
sina('60 sn dolmadan yeni kod → 429 ve bekleme süresi', r.status === 429 && j?.bekle > 0 && j.bekle <= 60, JSON.stringify(j));
const yanlis = kod1 === '000000' ? '111111' : '000000';
for (let i = 1; i <= 5; i++) { r = await gonder('/api/giris/dogrula', { kod: yanlis }); if (r.status !== 401) break; }
sina('5 yanlış deneme → her biri 401', r.status === 401, r.status);
r = await gonder('/api/giris/dogrula', { kod: kod1 }); sina('5 yanlıştan sonra doğru kod da kabul edilmez → 429', r.status === 429, r.status);

console.log('  (60 sn kod bekleme süresi bekleniyor…)');
await bekle(61000);
r = await gonder('/api/giris/kod', {}); sina('bekleme sonrası yeni kod → 200', r.status === 200, r.status);
const kod2 = epostalar.at(-1)?.govde.subject.match(/(\d{6})/)?.[1];
r = await gonder('/api/giris/dogrula', { kod: kod2 === '000000' ? '111111' : '000000' }); sina('yanlış kod → 401', r.status === 401);
r = await gonder('/api/giris/dogrula', { kod: kod2 });
const cerezBasligi = r.headers.get('set-cookie') || '';
sina('doğru kod → 200 ve oturum çerezi (HttpOnly, Secure, SameSite=Lax, 7 gün)', r.status === 200 && /^oturum=\d+\.[\w-]+;/.test(cerezBasligi) && /HttpOnly/.test(cerezBasligi) && /Secure/.test(cerezBasligi) && /SameSite=Lax/.test(cerezBasligi) && /Max-Age=604800/.test(cerezBasligi), cerezBasligi);
const cerez = cerezBasligi.split(';')[0];
r = await gonder('/api/giris/dogrula', { kod: kod2 }); sina('kod tek kullanımlık → ikinci kez 400', r.status === 400, r.status);

console.log('Yönetim');
r = await al('/api/yonetim', { headers: { cookie: cerez } }); j = await jsonAl(r);
sina('GET /api/yonetim oturumla → 200', r.status === 200 && j?.oyunlar);
const bozuk = cerez.replace(/.$/, c => (c === 'A' ? 'B' : 'A'));
r = await al('/api/yonetim', { headers: { cookie: bozuk } }); sina('imzası bozuk çerez → 401', r.status === 401);
r = await al('/api/yonetim', { headers: { cookie: 'oturum=1000.abc' } }); sina('süresi geçmiş çerez → 401', r.status === 401);
r = await gonder('/api/yonetim', { islem: 'oyun', id: 'hece', yayinda: false }, cerez); sina('oyun gizle → 200', r.status === 200);
r = await gonder('/api/yonetim', { islem: 'oyun', id: 'yok' }, cerez); sina('bilinmeyen oyun → 400', r.status === 400);
r = await gonder('/api/yonetim', { islem: 'duyuru-ekle', metin: 'Yarın veli toplantısı var.', emoji: '📅' }, cerez); j = await jsonAl(r);
const duyuruId = j?.duyurular?.[0]?.id;
sina('duyuru ekle → 200', r.status === 200 && !!duyuruId);
r = await gonder('/api/yonetim', { islem: 'duyuru-ekle', metin: 'Eski duyuru', bitis: '2020-01-01' }, cerez); sina('süresi geçmiş duyuru ekle → 200', r.status === 200);
r = await gonder('/api/yonetim', { islem: 'duyuru-ekle', metin: '   ' }, cerez); sina('boş duyuru → 400', r.status === 400);
r = await al('/api/ayarlar'); j = await jsonAl(r);
sina('herkese açık ayarlarda oyun gizli, yalnız geçerli duyuru görünür', j?.oyunlar.hece === false && j.duyurular.length === 1 && j.duyurular[0].metin === 'Yarın veli toplantısı var.', JSON.stringify(j));
r = await gonder('/api/yonetim', { islem: 'duyuru-durum', id: duyuruId, aktif: false }, cerez); sina('duyuru yayından kaldır → 200', r.status === 200);
r = await al('/api/ayarlar'); j = await jsonAl(r); sina('yayından kalkan duyuru görünmez', j?.duyurular.length === 0);
r = await gonder('/api/yonetim', { islem: 'duyuru-sil', id: duyuruId }, cerez); j = await jsonAl(r);
sina('duyuru sil → 200, panelde 1 duyuru kalır', r.status === 200 && j?.duyurular.length === 1);
r = await gonder('/api/yonetim', { islem: 'oyun', id: 'hece', yayinda: true }, cerez);
r = await al('/api/ayarlar'); j = await jsonAl(r); sina('oyun yeniden açılır', j?.oyunlar.hece === true);
console.log('Ders föyleri');
const pdfBayt = new TextEncoder().encode('%PDF-1.4\n% sahte föy\n%%EOF\n');
const foyFormu = (alanlar) => { const f = new FormData(); for (const [k, v] of Object.entries(alanlar)) f.append(k, v); return f; };
const foyGonder = (f, c = cerez) => al('/api/yonetim/foyler', { method: 'POST', headers: c ? { cookie: c } : {}, body: f });
r = await al('/api/foyler'); j = await jsonAl(r); sina('GET /api/foyler → 200, boş liste', r.status === 200 && Array.isArray(j?.foyler) && j.foyler.length === 0, JSON.stringify(j));
r = await foyGonder(foyFormu({ baslik: 'X', pdf: new Blob([pdfBayt], { type: 'application/pdf' }) }), null); sina('oturumsuz föy yükleme → 401', r.status === 401, r.status);
r = await foyGonder(foyFormu({ baslik: 'X', pdf: new Blob(['merhaba'], { type: 'application/pdf' }) })); sina('PDF olmayan dosya → 400', r.status === 400, r.status);
r = await foyGonder(foyFormu({ baslik: '  ', pdf: new Blob([pdfBayt], { type: 'application/pdf' }) })); sina('boş başlık → 400', r.status === 400, r.status);
r = await foyGonder(foyFormu({ baslik: 'X', pdf: new Blob([pdfBayt]), kapak: new Blob(['<svg/>'], { type: 'image/svg+xml' }) })); sina('SVG önizleme reddedilir → 400', r.status === 400, r.status);
r = await foyGonder(foyFormu({ baslik: 'Hece Çalışma Sayfası', etiket: 'Okuma • 1. Sınıf', aciklama: 'Açık ve kapalı heceler.', sayfa: '3',
  pdf: new Blob([pdfBayt], { type: 'application/pdf' }), kapak: new Blob([new Uint8Array([1, 2, 3])], { type: 'image/webp' }) }));
j = await jsonAl(r); const foyId = j?.id;
sina('föy yükle → 200 ve kimlik', r.status === 200 && /^[a-f0-9]{12}$/.test(foyId || ''), JSON.stringify(j));
r = await foyGonder(foyFormu({ baslik: 'İkinci Föy', pdf: new Blob([pdfBayt]) })); j = await jsonAl(r); const foyId2 = j?.id;
sina('önizlemesiz ikinci föy → 200, liste başında', r.status === 200 && j?.foyler?.[0]?.id === foyId2 && j.foyler[0].kapak === false);
r = await al('/api/foyler'); j = await jsonAl(r);
const f1 = j?.foyler?.find(x => x.id === foyId);
sina('herkese açık listede 2 föy, bilgiler doğru', j?.foyler?.length === 2 && f1?.baslik === 'Hece Çalışma Sayfası' && f1.sayfa === 3 && f1.dosyaAdi === 'hece-calisma-sayfasi.pdf' && !!f1.kapakAdres, JSON.stringify(j));
r = await al(`/api/foy/${foyId}.pdf`); let b = new Uint8Array(await r.arrayBuffer());
sina('PDF sunulur (application/pdf, aynı baytlar, dosya adı)', r.status === 200 && r.headers.get('content-type') === 'application/pdf' && b.length === pdfBayt.length && /hece-calisma-sayfasi\.pdf/.test(r.headers.get('content-disposition') || ''), r.status);
r = await al(`/api/foy/${foyId}.kapak`); b = new Uint8Array(await r.arrayBuffer());
sina('önizleme sunulur (image/webp)', r.status === 200 && r.headers.get('content-type') === 'image/webp' && b.length === 3, r.headers.get('content-type'));
r = await al(`/api/foy/${foyId2}.kapak`); sina('önizlemesi olmayan föyün kapağı → 404', r.status === 404, r.status); await r.arrayBuffer();
r = await al('/api/foy/abc.pdf'); sina('geçersiz föy yolu → 404', r.status === 404, r.status); await r.arrayBuffer();
r = await gonder('/api/yonetim/foyler', { islem: 'durum', id: foyId, aktif: false }, cerez); sina('föy gizle → 200', r.status === 200, r.status);
r = await al('/api/foyler'); j = await jsonAl(r); sina('gizli föy herkese açık listede yok', j?.foyler?.length === 1 && j.foyler[0].id === foyId2);
r = await al(`/api/foy/${foyId}.pdf`); sina('gizli föyün PDF\'i oturumsuz → 404', r.status === 404, r.status); await r.arrayBuffer();
r = await al(`/api/foy/${foyId}.pdf`, { headers: { cookie: cerez } }); sina('gizli föyün PDF\'i öğretmene açık', r.status === 200, r.status); await r.arrayBuffer();
r = await gonder('/api/yonetim/foyler', { islem: 'durum', id: foyId, aktif: true }, cerez);
r = await gonder('/api/yonetim/foyler', { islem: 'sira', id: foyId, yon: 'yukari' }, cerez); j = await jsonAl(r);
sina('sıra: föy yukarı taşınır', j?.foyler?.[0]?.id === foyId);
r = await gonder('/api/yonetim/foyler', { islem: 'duzenle', id: foyId, baslik: 'Hece Föyü', etiket: '', aciklama: 'Yeni açıklama' }, cerez); j = await jsonAl(r);
sina('düzenle → başlık ve açıklama değişir', j?.foyler?.[0]?.baslik === 'Hece Föyü' && j.foyler[0].aciklama === 'Yeni açıklama' && j.foyler[0].etiket === '');
r = await gonder('/api/yonetim/foyler', { islem: 'duzenle', id: foyId, baslik: ' ' }, cerez); sina('boş başlıkla düzenleme → 400', r.status === 400);
r = await gonder('/api/yonetim/foyler', { islem: 'sil', id: foyId2 }, cerez); j = await jsonAl(r);
sina('föy sil → listede 1 föy kalır', r.status === 200 && j?.foyler?.length === 1);
r = await al(`/api/foy/${foyId2}.pdf`); sina('silinen föyün PDF\'i → 404', r.status === 404, r.status); await r.arrayBuffer();
r = await al('/api/yonetim/foyler'); sina('GET /api/yonetim/foyler oturumsuz → 401', r.status === 401);
r = await al('/foyler/'); t = await r.text(); sina('/foyler/ sayfası → 200 ve API\'yi okur', r.status === 200 && t.includes('/api/foyler'));

r = await gonder('/api/yonetim', { islem: 'bilinmez' }, cerez); sina('bilinmeyen işlem → 400', r.status === 400);
r = await gonder('/api/yonetim', { islem: 'cikis' }, cerez);
sina('çıkış → çerez silinir (Max-Age=0)', r.status === 200 && /oturum=;.*Max-Age=0/.test(r.headers.get('set-cookie') || ''));

console.log(`\nSonuç: ${gecen} geçti, ${kalan} kaldı`);
if (kalan) console.log('\nwrangler günlüğünün sonu:\n' + gunluk.slice(-2000));
bitir(kalan ? 1 : 0);
