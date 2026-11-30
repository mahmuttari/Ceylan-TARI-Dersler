// POST /api/giris/kod — kayıtlı öğretmen e-postasına 6 haneli giriş kodu gönderir (Resend).
// Kod 10 dakika geçerlidir; 60 saniyede bir yeni kod istenebilir.
import { randomInt } from 'node:crypto';
import { json, kvOku, kvYaz, kodOzeti } from '../ortak.mjs';

const BEKLEME_SN = 60, GECERLILIK_SN = 600;

function maskele(adres) {
  const [ad, alan] = String(adres).split('@');
  if (!alan) return adres;
  return (ad.length <= 2 ? ad[0] + '*' : ad.slice(0, 2) + '*'.repeat(Math.max(1, ad.length - 2))) + '@' + alan;
}

export default async (req, env) => {
  if (req.method !== 'POST') return json({ hata: 'Yöntem desteklenmiyor.' }, 405);
  const adres = env.ADMIN_EMAIL, anahtar = env.RESEND_API_KEY, gonderen = env.MAIL_FROM;
  if (!adres || !anahtar || !gonderen) return json({ hata: 'E-posta ayarları eksik.' }, 500);

  const durum = (await kvOku(env, 'giris-durum')) || {};
  const simdi = Date.now();
  if (durum.sonGonderim && simdi - durum.sonGonderim < BEKLEME_SN * 1000) {
    const bekle = Math.ceil((BEKLEME_SN * 1000 - (simdi - durum.sonGonderim)) / 1000);
    return json({ hata: `Yeni kod için ${bekle} saniye bekleyin.`, bekle }, 429);
  }

  const kod = String(randomInt(0, 1000000)).padStart(6, '0');
  let r;
  try {
    // RESEND_URL yalnız yerel sınamada sahte sunucuyu gösterir (araclar/api-sina.mjs); canlıda tanımsızdır.
    r = await fetch(env.RESEND_URL || 'https://api.resend.com/emails', {
      method: 'POST',
      headers: { authorization: 'Bearer ' + anahtar, 'content-type': 'application/json' },
      body: JSON.stringify({
        from: gonderen, to: [adres],
        subject: `Öğretmen paneli giriş kodu: ${kod}`,
        text: `ceylanogretmen.com öğretmen paneli giriş kodunuz: ${kod}\n\nKod 10 dakika geçerlidir. Bu girişi siz başlatmadıysanız bu e-postayı yok sayın.`,
        html: `<p>ceylanogretmen.com öğretmen paneli giriş kodunuz:</p><p style="font-size:32px;font-weight:700;letter-spacing:6px">${kod}</p><p>Kod 10 dakika geçerlidir. Bu girişi siz başlatmadıysanız bu e-postayı yok sayın.</p>`,
      }),
    });
  } catch (e) {
    console.error('Resend bağlantı hatası', String(e).slice(0, 300));
    return json({ hata: 'E-posta gönderilemedi. Biraz sonra yeniden deneyin.' }, 502);
  }
  if (!r.ok) {
    const metin = await r.text().catch(() => '');
    console.error('Resend hata', r.status, metin.slice(0, 300));
    return json({ hata: 'E-posta gönderilemedi. Biraz sonra yeniden deneyin.' }, 502);
  }
  await kvYaz(env, 'giris-durum', { kodOzeti: kodOzeti(env, kod), bitis: simdi + GECERLILIK_SN * 1000, sonGonderim: simdi, deneme: 0 });
  return json({ ok: true, adres: maskele(adres) });
};
