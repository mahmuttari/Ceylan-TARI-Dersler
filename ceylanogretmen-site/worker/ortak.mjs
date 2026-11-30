// Öğretmen paneli uçlarının ortak parçaları: ayar deposu (Cloudflare KV), oturum çerezi, yanıt yardımcıları.
// Netlify'daki netlify/ortak.mjs'in Cloudflare karşılığıdır; sözleşme (yollar, gövdeler, çerez, KV anahtarları) aynıdır.
// Netlify Blobs "site-ayarlari" deposu → KV bağlaması env.AYARLAR; anahtarlar aynı: "ayarlar", "giris-durum".
import { createHmac, timingSafeEqual } from 'node:crypto';

export const OYUNLAR = ['anetil', 'a-harfi', 'n-harfi', 'hece', 'balon', 'hece-balon'];
export const OTURUM_SURESI_SN = 7 * 24 * 3600;      // panelde oturum 7 gün açık kalır
const COOKIE = 'oturum';

export const json = (veri, durum = 200, ekBaslik = {}) =>
  new Response(JSON.stringify(veri), {
    status: durum,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', 'x-content-type-options': 'nosniff', ...ekBaslik },
  });

// KV okuma/yazma: değerler JSON metni olarak saklanır.
export const kvOku = (env, anahtar) => env.AYARLAR.get(anahtar, 'json');
export const kvYaz = (env, anahtar, deger) => env.AYARLAR.put(anahtar, JSON.stringify(deger));

export async function ayarlariOku(env) {
  const a = (await kvOku(env, 'ayarlar')) || {};
  const oyunlar = {};
  for (const id of OYUNLAR) oyunlar[id] = !(a.oyunlar && a.oyunlar[id] === false);
  return { oyunlar, duyurular: Array.isArray(a.duyurular) ? a.duyurular : [], guncelleme: a.guncelleme || null };
}
export async function ayarlariYaz(env, a) {
  a.guncelleme = new Date().toISOString();
  await kvYaz(env, 'ayarlar', a);
  return a;
}
// Ana sayfa yalnız yayındaki duyuruları görür; süresi dolanlar ve gizlenenler çıkar.
export function herkeseAcik(a) {
  const bugun = new Date().toISOString().slice(0, 10);
  return { oyunlar: a.oyunlar, duyurular: a.duyurular.filter(d => d.aktif !== false && !(d.bitis && d.bitis < bugun)) };
}

const sir = (env) => {
  const s = env.OTURUM_SIRRI;
  if (!s) throw new Error('OTURUM_SIRRI tanımlı değil');
  return s;
};
const imza = (env, veri) => createHmac('sha256', sir(env)).update(veri).digest('base64url');

export function oturumCerezi(env) {
  const bitis = Math.floor(Date.now() / 1000) + OTURUM_SURESI_SN;
  const govde = `${bitis}.${imza(env, String(bitis))}`;
  return `${COOKIE}=${govde}; Path=/; Max-Age=${OTURUM_SURESI_SN}; HttpOnly; Secure; SameSite=Lax`;
}
export const cerezSil = () => `${COOKIE}=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax`;

export function oturumGecerli(req, env) {
  const ham = req.headers.get('cookie') || '';
  const m = ham.match(new RegExp('(?:^|;\\s*)' + COOKIE + '=([^;]+)'));
  if (!m) return false;
  const [bitis, im] = m[1].split('.');
  if (!bitis || !im || !/^\d+$/.test(bitis)) return false;
  if (Number(bitis) < Math.floor(Date.now() / 1000)) return false;
  const beklenen = Buffer.from(imza(env, bitis));
  const gelen = Buffer.from(im);
  return beklenen.length === gelen.length && timingSafeEqual(beklenen, gelen);
}

export const kodOzeti = (env, kod) => createHmac('sha256', sir(env)).update('giris-kodu:' + kod).digest('hex');
