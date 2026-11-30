// GET /api/ayarlar — ana sayfanın okuduğu herkese açık ayarlar: gizli oyunlar ve yayındaki duyurular.
import { json, ayarlariOku, herkeseAcik } from '../ortak.mjs';

export default async () => {
  try { return json(herkeseAcik(await ayarlariOku())); }
  catch (e) { return json({ hata: 'Ayarlar okunamadı.' }, 500); }
};
export const config = { path: '/api/ayarlar' };
