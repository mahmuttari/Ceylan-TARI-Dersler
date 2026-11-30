// POST /api/giris/kod — kayıtlı öğretmen e-postasına 6 haneli giriş kodu gönderir (Resend).
// Kod 10 dakika geçerlidir; 60 saniyede bir yeni kod istenebilir.
import { randomInt } from 'node:crypto';
import { json, depo, kodOzeti } from '../ortak.mjs';

const BEKLEME_SN = 60, GECERLILIK_SN = 600;

function maskele(adres) {
  const [ad, alan] = String(adres).split('@');
  if (!alan) return adres;
  return (ad.length <= 2 ? ad[0] + '*' : ad.slice(0, 2) + '*'.repeat(Math.max(1, ad.length - 2))) + '@' + alan;
}

export default async (req) => {
  if (req.method !== 'POST') return json({ hata: 'Yöntem desteklenmiyor.' }, 405);
  const adres = process.env.ADMIN_EMAIL, anahtar = process.env.RESEND_API_KEY, gonderen = process.env.MAIL_FROM;
  if (!adres || !anahtar || !gonderen) return json({ hata: 'E-posta ayarları eksik.' }, 500);

  const d = depo();
  const durum = (await d.get('giris-durum', { type: 'json' })) || {};
  const simdi = Date.now();
  if (durum.sonGonderim && simdi - durum.sonGonderim < BEKLEME_SN * 1000) {
    const bekle = Math.ceil((BEKLEME_SN * 1000 - (simdi - durum.sonGonderim)) / 1000);
    return json({ hata: `Yeni kod için ${bekle} saniye bekleyin.`, bekle }, 429);
  }

  const kod = String(randomInt(0, 1000000)).padStart(6, '0');
  const r = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { authorization: 'Bearer ' + anahtar, 'content-type': 'application/json' },
    body: JSON.stringify({
      from: gonderen, to: [adres],
      subject: `Öğretmen paneli giriş kodu: ${kod}`,
      text: `ceylanogretmen.com öğretmen paneli giriş kodunuz: ${kod}\n\nKod 10 dakika geçerlidir. Bu girişi siz başlatmadıysanız bu e-postayı yok sayın.`,
      html: `<p>ceylanogretmen.com öğretmen paneli giriş kodunuz:</p><p style="font-size:32px;font-weight:700;letter-spacing:6px">${kod}</p><p>Kod 10 dakika geçerlidir. Bu girişi siz başlatmadıysanız bu e-postayı yok sayın.</p>`,
    }),
  });
  if (!r.ok) {
    const metin = await r.text().catch(() => '');
    console.error('Resend hata', r.status, metin.slice(0, 300));
    return json({ hata: 'E-posta gönderilemedi. Biraz sonra yeniden deneyin.' }, 502);
  }
  await d.setJSON('giris-durum', { kodOzeti: kodOzeti(kod), bitis: simdi + GECERLILIK_SN * 1000, sonGonderim: simdi, deneme: 0 });
  return json({ ok: true, adres: maskele(adres) });
};
export const config = { path: '/api/giris/kod' };
