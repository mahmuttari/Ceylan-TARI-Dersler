// GET /api/ayarlar — ana sayfanın okuduğu herkese açık ayarlar: gizli oyunlar ve yayındaki duyurular.
import { json, ayarlariOku, herkeseAcik } from '../ortak.mjs';

export default async (req, env) => {
  try { return json(herkeseAcik(await ayarlariOku(env))); }
  catch (e) { console.error('ayarlar', e); return json({ hata: 'Ayarlar okunamadı.' }, 500); }
};
