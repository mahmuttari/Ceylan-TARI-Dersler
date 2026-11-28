// POST /api/giris/dogrula {kod} — kodu denetler, doğruysa imzalı oturum çerezi verir. En çok 5 yanlış deneme.
import { timingSafeEqual } from 'node:crypto';
import { json, depo, kodOzeti, oturumCerezi } from '../ortak.mjs';

export default async (req) => {
  if (req.method !== 'POST') return json({ hata: 'Yöntem desteklenmiyor.' }, 405);
  let govde = {}; try { govde = await req.json(); } catch {}
  const kod = String(govde.kod || '').replace(/\D/g, '');
  if (kod.length !== 6) return json({ hata: '6 haneli kodu girin.' }, 400);

  const d = depo();
  const durum = (await d.get('giris-durum', { type: 'json' })) || {};
  if (!durum.kodOzeti || !durum.bitis) return json({ hata: 'Önce giriş kodu isteyin.' }, 400);
  if (Date.now() > durum.bitis) return json({ hata: 'Kodun süresi doldu. Yeni kod isteyin.' }, 400);
  if ((durum.deneme || 0) >= 5) return json({ hata: 'Çok fazla yanlış deneme. Yeni kod isteyin.' }, 429);

  const a = Buffer.from(kodOzeti(kod)), b = Buffer.from(durum.kodOzeti);
  const dogru = a.length === b.length && timingSafeEqual(a, b);
  if (!dogru) {
    await d.setJSON('giris-durum', { ...durum, deneme: (durum.deneme || 0) + 1 });
    return json({ hata: 'Kod yanlış.' }, 401);
  }
  await d.setJSON('giris-durum', { sonGonderim: durum.sonGonderim });   // kod tek kullanımlık
  return json({ ok: true }, 200, { 'set-cookie': oturumCerezi(req) });
};
export const config = { path: '/api/giris/dogrula' };
