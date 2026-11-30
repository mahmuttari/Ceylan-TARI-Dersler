// Ders föyleri (PDF çalışma sayfaları). Öğretmen panelden yükler; /foyler/ sayfası listeyi buradan okur.
// KV (AYARLAR) anahtarları: "foyler" (liste, JSON), "foy-pdf:<id>" (PDF baytları), "foy-kapak:<id>" (ilk sayfa önizlemesi, webp/jpeg/png).
//   GET  /api/foyler                 herkese açık liste (yalnız yayındakiler)
//   GET  /api/foy/<id>.pdf           PDF (yayındaysa)
//   GET  /api/foy/<id>.kapak         önizleme görseli
//   GET  /api/yonetim/foyler         (oturum) tüm liste
//   POST /api/yonetim/foyler         (oturum) multipart: pdf, kapak?, baslik, aciklama?, etiket?, sayfa?  → yeni föy
//   POST /api/yonetim/foyler         (oturum) JSON {islem:'durum'|'sil'|'duzenle'|'sira', id, ...}
import { randomBytes } from 'node:crypto';
import { json, kvOku, kvYaz, oturumGecerli } from '../ortak.mjs';

const PDF_EN_FAZLA = 20 * 1024 * 1024;      // KV değer sınırı 25 MiB; payı bırak
const KAPAK_EN_FAZLA = 1024 * 1024;
const KAPAK_TURLERI = ['image/webp', 'image/jpeg', 'image/png'];
const LISTE_EN_FAZLA = 200;

const metin = (v, n) => String(v ?? '').replace(/\s+/g, ' ').trim().slice(0, n);
const listeOku = async (env) => { const l = await kvOku(env, 'foyler'); return Array.isArray(l) ? l : []; };
const listeYaz = (env, l) => kvYaz(env, 'foyler', l);
// İndirilen dosyanın adı: Türkçe harfler ASCII'ye, gerisi tire.
export function dosyaAdi(baslik) {
  const tr = { ç: 'c', ğ: 'g', ı: 'i', İ: 'i', ö: 'o', ş: 's', ü: 'u', Ç: 'c', Ğ: 'g', Ö: 'o', Ş: 's', Ü: 'u' };
  const s = String(baslik).replace(/[çğıİöşüÇĞÖŞÜ]/g, h => tr[h]).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  return (s || 'ders-foyu').slice(0, 60);
}
const acikBilgi = (f) => ({
  id: f.id, baslik: f.baslik, aciklama: f.aciklama, etiket: f.etiket, sayfa: f.sayfa || null, boyut: f.boyut,
  kapak: !!f.kapak, olusturma: f.olusturma,
  pdf: `/api/foy/${f.id}.pdf`, kapakAdres: f.kapak ? `/api/foy/${f.id}.kapak` : null, dosyaAdi: dosyaAdi(f.baslik) + '.pdf',
});
const yonetimListesi = (l) => l.map(x => ({ ...acikBilgi(x), aktif: x.aktif !== false }));

// GET /api/foyler
export async function foyListesi(req, env) {
  if (req.method !== 'GET') return json({ hata: 'Yöntem desteklenmiyor.' }, 405);
  return json({ foyler: (await listeOku(env)).filter(f => f.aktif !== false).map(acikBilgi) });
}

// GET /api/foy/<id>.pdf | .kapak
export async function foyDosyasi(req, env) {
  if (req.method !== 'GET' && req.method !== 'HEAD') return json({ hata: 'Yöntem desteklenmiyor.' }, 405);
  const m = new URL(req.url).pathname.match(/^\/api\/foy\/([a-f0-9]{12})\.(pdf|kapak)$/);
  if (!m) return json({ hata: 'Bulunamadı.' }, 404);
  const [, id, tur] = m;
  const f = (await listeOku(env)).find(x => x.id === id);
  // Gizli föyün dosyası yalnız oturum açmış öğretmene gösterilir (panelde önizleme için).
  if (!f || (f.aktif === false && !oturumGecerli(req, env))) return json({ hata: 'Bulunamadı.' }, 404);
  const { value, metadata } = await env.AYARLAR.getWithMetadata(`foy-${tur}:${id}`, 'arrayBuffer');
  if (!value) return json({ hata: 'Bulunamadı.' }, 404);
  const baslik = {
    'content-type': tur === 'pdf' ? 'application/pdf' : (metadata && metadata.tur) || 'image/webp',
    'cache-control': f.aktif === false ? 'private, no-store' : 'public, max-age=3600',
    'x-content-type-options': 'nosniff',
  };
  if (tur === 'pdf') baslik['content-disposition'] = `inline; filename="${dosyaAdi(f.baslik)}.pdf"`;
  return new Response(req.method === 'HEAD' ? null : value, { headers: baslik });
}

// /api/yonetim/foyler
export async function foyYonetim(req, env) {
  if (!oturumGecerli(req, env)) return json({ hata: 'Giriş gerekli.' }, 401);
  if (req.method === 'GET') return json({ foyler: yonetimListesi(await listeOku(env)) });
  if (req.method !== 'POST') return json({ hata: 'Yöntem desteklenmiyor.' }, 405);
  if ((req.headers.get('content-type') || '').startsWith('multipart/form-data')) return foyEkle(req, env);

  let g = {}; try { g = (await req.json()) || {}; } catch {}
  const l = await listeOku(env);
  const f = l.find(x => x.id === g.id);
  if (!f) return json({ hata: 'Föy bulunamadı.' }, 404);
  switch (g.islem) {
    case 'durum':
      f.aktif = g.aktif !== false;
      break;
    case 'duzenle': {
      const b = metin(g.baslik, 80);
      if (!b) return json({ hata: 'Başlık boş olamaz.' }, 400);
      f.baslik = b; f.aciklama = metin(g.aciklama, 300); f.etiket = metin(g.etiket, 40);
      break;
    }
    case 'sira': {
      const i = l.indexOf(f), j = i + (g.yon === 'asagi' ? 1 : -1);
      if (j >= 0 && j < l.length) [l[i], l[j]] = [l[j], l[i]];
      break;
    }
    case 'sil':
      l.splice(l.indexOf(f), 1);
      await listeYaz(env, l);
      await Promise.all([env.AYARLAR.delete(`foy-pdf:${f.id}`), env.AYARLAR.delete(`foy-kapak:${f.id}`)]);
      return json({ foyler: yonetimListesi(l) });
    default:
      return json({ hata: 'Bilinmeyen işlem.' }, 400);
  }
  await listeYaz(env, l);
  return json({ foyler: yonetimListesi(l) });
}

async function foyEkle(req, env) {
  let form;
  try { form = await req.formData(); } catch { return json({ hata: 'Form okunamadı.' }, 400); }
  const baslik = metin(form.get('baslik'), 80);
  if (!baslik) return json({ hata: 'Başlık boş olamaz.' }, 400);
  const pdf = form.get('pdf');
  if (!pdf || typeof pdf === 'string') return json({ hata: 'PDF dosyası seçilmedi.' }, 400);
  if (pdf.size > PDF_EN_FAZLA) return json({ hata: 'PDF en fazla 20 MB olabilir.' }, 413);
  const pdfBayt = await pdf.arrayBuffer();
  if (new TextDecoder().decode(new Uint8Array(pdfBayt, 0, Math.min(5, pdfBayt.byteLength))) !== '%PDF-') return json({ hata: 'Dosya PDF değil.' }, 400);

  let kapakBayt = null, kapakTur = null;
  const kapak = form.get('kapak');
  if (kapak && typeof kapak !== 'string' && kapak.size) {
    if (!KAPAK_TURLERI.includes(kapak.type) || kapak.size > KAPAK_EN_FAZLA) return json({ hata: 'Önizleme görseli uygun değil.' }, 400);
    kapakBayt = await kapak.arrayBuffer(); kapakTur = kapak.type;
  }
  const l = await listeOku(env);
  if (l.length >= LISTE_EN_FAZLA) return json({ hata: 'Föy sayısı sınırına ulaşıldı; eskilerden silin.' }, 400);

  const id = randomBytes(6).toString('hex');
  const sayfa = Number(form.get('sayfa'));
  await env.AYARLAR.put(`foy-pdf:${id}`, pdfBayt);
  if (kapakBayt) await env.AYARLAR.put(`foy-kapak:${id}`, kapakBayt, { metadata: { tur: kapakTur } });
  l.unshift({
    id, baslik, aciklama: metin(form.get('aciklama'), 300), etiket: metin(form.get('etiket'), 40),
    sayfa: Number.isInteger(sayfa) && sayfa > 0 && sayfa < 1000 ? sayfa : null,
    boyut: pdf.size, kapak: !!kapakBayt, aktif: form.get('aktif') !== 'hayir', olusturma: new Date().toISOString(),
  });
  await listeYaz(env, l);
  return json({ ok: true, id, foyler: yonetimListesi(l) });
}
