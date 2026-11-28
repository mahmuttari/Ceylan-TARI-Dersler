# ceylanogretmen.com kaynak dosyaları

Site Netlify'da el ile yayınlanır (bağlı depo yok; proje `ceylanogretmen`). Bu klasör, 28 Kasım 2026'da
canlı siteden alınan ve yeniden yazılan kaynakları tutar; bir sonraki yayın buradan yapılır.

- `index.html`: ana sayfa (oyun kartları, oyun çerçevesi). Oyunlar `oyunlar/` klasöründen yüklenir.
- `yonetim/index.html`: öğretmen paneli (e-posta ile giriş kodu, oyun gizleme, duyurular).
- `netlify/functions/`: panelin API'si; kaynağı kaybolduğu için 28 Kasım 2026'da aynı sözleşmeyle yeniden yazıldı.
  `ayarlar` (GET /api/ayarlar), `giris-kod` (POST /api/giris/kod, Resend ile e-posta), `giris-dogrula`
  (POST /api/giris/dogrula, HMAC imzalı 7 günlük oturum çerezi), `yonetim` (GET/POST /api/yonetim).
  Ortak kod `netlify/ortak.mjs`. Ayarlar Netlify Blobs `site-ayarlari` deposunda (`ayarlar`, `giris-durum`).
- Ortam değişkenleri Netlify'da tanımlıdır, depoya yazılmaz: `RESEND_API_KEY`, `MAIL_FROM`, `ADMIN_EMAIL`, `OTURUM_SIRRI`.

Görünürlük (28 Kasım 2026):
- Her oyun `oyunlar/<id>.html` ayrı dosyasıdır; ana sayfa (~30 KB) oyunu yalnız açılınca iframe'e yükler.
  Oyun dosyalarında `noindex` ve tanıtım sayfasına kanonik bağ vardır.
- `oyun/<slug>/`: Google için oyun tanıtım sayfaları (ne öğretir, nasıl oynanır, Oyna düğmesi, LearningResource
  yapılandırılmış verisi). Panelden gizlenen oyunun sayfasında "Oyna" yerine "kapalı" yazar.
- `oyunlar.json` oyun bilgilerinin tek kaynağıdır; `python3 araclar/site-derle.py` oyun dosyalarını depodaki
  kaynaklardan günceller, tanıtım sayfalarını, `sitemap.xml` ve `robots.txt`'yi yazar.
- `favicon.ico`, `simge/`, `site.webmanifest`, `gorsel/og-*.jpg` (paylaşım görselleri).
- Search Console doğrulama etiketi ana sayfada `<!--__GOOGLE_DOGRULAMA__-->` yerine konur.

Yayın (bu klasörün içinden; Netlify belirteci ortamdan gelir):

```sh
npm install
netlify link --id 64d1f71b-a2e3-4130-ad61-45b9252a782e
netlify deploy --no-build --dir . --functions netlify/functions          # taslak önizleme
netlify deploy --no-build --prod --dir . --functions netlify/functions   # canlı
```

`--no-build` gerekir: bulut ortamında CLI'nin eklenti sorgusu yetki hatası veriyor, dosyalar zaten hazırdır.
