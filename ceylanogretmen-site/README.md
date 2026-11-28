# ceylanogretmen.com kaynak dosyaları

Site Netlify'da el ile yayınlanır (bağlı depo yok; proje `ceylanogretmen`). Bu klasör, 28 Kasım 2026'da
canlı siteden alınan ve yeniden yazılan kaynakları tutar; bir sonraki yayın buradan yapılır.

- `index.html`: ana sayfa. Her oyun `<script type="text/plain" id="src-...">` içinde tam HTML olarak gömülüdür
  (`</script` → `<\/script`, `<!--` → `<\!--` kaçışlı) ve açılınca iframe `srcdoc` ile çalışır.
  Balon Avı için güncel kaynak `../dersler/1i-vur-balon-avi.html` dosyasıdır; değişince aynı kaçışlamayla
  `src-balon` bloğunun içine yeniden yazılır.
- `yonetim/index.html`: öğretmen paneli (e-posta ile giriş kodu, oyun gizleme, duyurular).
- `netlify/functions/`: panelin API'si; kaynağı kaybolduğu için 28 Kasım 2026'da aynı sözleşmeyle yeniden yazıldı.
  `ayarlar` (GET /api/ayarlar), `giris-kod` (POST /api/giris/kod, Resend ile e-posta), `giris-dogrula`
  (POST /api/giris/dogrula, HMAC imzalı 7 günlük oturum çerezi), `yonetim` (GET/POST /api/yonetim).
  Ortak kod `netlify/ortak.mjs`. Ayarlar Netlify Blobs `site-ayarlari` deposunda (`ayarlar`, `giris-durum`).
- Ortam değişkenleri Netlify'da tanımlıdır, depoya yazılmaz: `RESEND_API_KEY`, `MAIL_FROM`, `ADMIN_EMAIL`, `OTURUM_SIRRI`.

Yayın (bu klasörün içinden; Netlify belirteci ortamdan gelir):

```sh
npm install
netlify link --id 64d1f71b-a2e3-4130-ad61-45b9252a782e
netlify deploy --no-build --dir . --functions netlify/functions          # taslak önizleme
netlify deploy --no-build --prod --dir . --functions netlify/functions   # canlı
```

`--no-build` gerekir: bulut ortamında CLI'nin eklenti sorgusu yetki hatası veriyor, dosyalar zaten hazırdır.
