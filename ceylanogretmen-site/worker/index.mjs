// ceylanogretmen.com — Cloudflare Worker girişi.
// Statik dosyalar Workers Static Assets'ten doğrudan sunulur (Worker çalışmaz, ücretsiz). Worker yalnız /api/* için çalışır
// (wrangler.jsonc › assets.run_worker_first). Yollar Netlify'daki işlevlerle aynıdır.
import { json } from './ortak.mjs';
import ayarlar from './islevler/ayarlar.mjs';
import girisKod from './islevler/giris-kod.mjs';
import girisDogrula from './islevler/giris-dogrula.mjs';
import yonetim from './islevler/yonetim.mjs';
import { foyListesi, foyDosyasi, foyYonetim } from './islevler/foyler.mjs';

const YOLLAR = {
  '/api/ayarlar': ayarlar,
  '/api/giris/kod': girisKod,
  '/api/giris/dogrula': girisDogrula,
  '/api/yonetim': yonetim,
  '/api/foyler': foyListesi,
  '/api/yonetim/foyler': foyYonetim,
};

export default {
  async fetch(req, env) {
    const yol = new URL(req.url).pathname;
    const islev = YOLLAR[yol] || (yol.startsWith('/api/foy/') ? foyDosyasi : null);
    if (!islev) {
      // /api/ dışındaki bir istek buraya düşerse (ör. yerel denemede) statik dosyalara bırak
      if (!yol.startsWith('/api/')) return env.ASSETS.fetch(req);
      return json({ hata: 'Bulunamadı.' }, 404);
    }
    try {
      return await islev(req, env);
    } catch (e) {
      // Panel her yanıtı JSON bekler; beklenmeyen hata Cloudflare'in HTML hata sayfası yerine JSON döner.
      console.error(yol, e && e.stack ? e.stack : e);
      return json({ hata: 'Sunucu hatası. Biraz sonra yeniden deneyin.' }, 500);
    }
  },
};
