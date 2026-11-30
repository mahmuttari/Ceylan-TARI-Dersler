// Öğretmen paneli işlevlerinin ortak parçaları: ayar deposu, oturum çerezi, yanıt yardımcıları.
import { getStore } from '@netlify/blobs';
import { createHmac, timingSafeEqual } from 'node:crypto';

export const DEPO = 'site-ayarlari';
export const OYUNLAR = ['anetil', 'a-harfi', 'n-harfi', 'hece', 'balon', 'hece-balon'];
export const OTURUM_SURESI_SN = 7 * 24 * 3600;      // panelde oturum 7 gün açık kalır
const COOKIE = 'oturum';

export const json = (veri, durum = 200, ekBaslik = {}) =>
  new Response(JSON.stringify(veri), {
    status: durum,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', 'x-content-type-options': 'nosniff', ...ekBaslik },
  });

export const depo = () => getStore(DEPO);

export async function ayarlariOku() {
  const a = (await depo().get('ayarlar', { type: 'json' })) || {};
  const oyunlar = {};
  for (const id of OYUNLAR) oyunlar[id] = !(a.oyunlar && a.oyunlar[id] === false);
  return { oyunlar, duyurular: Array.isArray(a.duyurular) ? a.duyurular : [], guncelleme: a.guncelleme || null };
}
export async function ayarlariYaz(a) {
  a.guncelleme = new Date().toISOString();
  await depo().setJSON('ayarlar', a);
  return a;
}
// Ana sayfa yalnız yayındaki duyuruları görür; süresi dolanlar ve gizlenenler çıkar.
export function herkeseAcik(a) {
  const bugun = new Date().toISOString().slice(0, 10);
  return { oyunlar: a.oyunlar, duyurular: a.duyurular.filter(d => d.aktif !== false && !(d.bitis && d.bitis < bugun)) };
}

const sir = () => {
  const s = process.env.OTURUM_SIRRI;
  if (!s) throw new Error('OTURUM_SIRRI tanımlı değil');
  return s;
};
const imza = (veri) => createHmac('sha256', sir()).update(veri).digest('base64url');

export function oturumCerezi(req) {
  const bitis = Math.floor(Date.now() / 1000) + OTURUM_SURESI_SN;
  const govde = `${bitis}.${imza(String(bitis))}`;
  return `${COOKIE}=${govde}; Path=/; Max-Age=${OTURUM_SURESI_SN}; HttpOnly; Secure; SameSite=Lax`;
}
export const cerezSil = () => `${COOKIE}=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax`;

export function oturumGecerli(req) {
  const ham = req.headers.get('cookie') || '';
  const m = ham.match(new RegExp('(?:^|;\\s*)' + COOKIE + '=([^;]+)'));
  if (!m) return false;
  const [bitis, im] = m[1].split('.');
  if (!bitis || !im || !/^\d+$/.test(bitis)) return false;
  if (Number(bitis) < Math.floor(Date.now() / 1000)) return false;
  const beklenen = Buffer.from(imza(bitis));
  const gelen = Buffer.from(im);
  return beklenen.length === gelen.length && timingSafeEqual(beklenen, gelen);
}

export const kodOzeti = (kod) => createHmac('sha256', sir()).update('giris-kodu:' + kod).digest('hex');

export async function govdeOku(req) {
  try { return (await req.json()) || {}; } catch { return {}; }
}
