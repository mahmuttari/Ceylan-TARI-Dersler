// /api/yonetim — oturum ister. GET: ayarlar. POST {islem}: oyun, duyuru-ekle, duyuru-durum, duyuru-sil, cikis.
import { randomUUID } from 'node:crypto';
import { json, ayarlariOku, ayarlariYaz, oturumGecerli, cerezSil, OYUNLAR } from '../ortak.mjs';

export default async (req) => {
  if (!oturumGecerli(req)) return json({ hata: 'Giriş gerekli.' }, 401);
  if (req.method === 'GET') return json(await ayarlariOku());
  if (req.method !== 'POST') return json({ hata: 'Yöntem desteklenmiyor.' }, 405);

  let g = {}; try { g = await req.json(); } catch {}
  const a = await ayarlariOku();
  switch (g.islem) {
    case 'cikis':
      return json({ ok: true }, 200, { 'set-cookie': cerezSil() });
    case 'oyun':
      if (!OYUNLAR.includes(g.id)) return json({ hata: 'Bilinmeyen oyun.' }, 400);
      a.oyunlar[g.id] = g.yayinda !== false;
      break;
    case 'duyuru-ekle': {
      const metin = String(g.metin || '').trim().slice(0, 280);
      if (!metin) return json({ hata: 'Duyuru metni boş.' }, 400);
      const bitis = /^\d{4}-\d{2}-\d{2}$/.test(g.bitis || '') ? g.bitis : null;
      const emoji = String(g.emoji || '📢').slice(0, 8);
      a.duyurular.unshift({ id: randomUUID(), metin, emoji, bitis, aktif: true, olusturma: new Date().toISOString() });
      a.duyurular = a.duyurular.slice(0, 50);
      break;
    }
    case 'duyuru-durum': {
      const d = a.duyurular.find(x => x.id === g.id);
      if (!d) return json({ hata: 'Duyuru bulunamadı.' }, 404);
      d.aktif = g.aktif !== false;
      break;
    }
    case 'duyuru-sil':
      a.duyurular = a.duyurular.filter(x => x.id !== g.id);
      break;
    default:
      return json({ hata: 'Bilinmeyen işlem.' }, 400);
  }
  return json(await ayarlariYaz(a));
};
export const config = { path: '/api/yonetim' };
