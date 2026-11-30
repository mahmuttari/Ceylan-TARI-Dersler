# ceylanogretmen.com kaynak dosyaları

Site **Cloudflare Workers**'a taşınıyor (Worker `ceylanogretmen`, hesap `a1073f0b…`, bölge `ceylanogretmen.com`).
Taşıma durumu ve kalan adımlar aşağıda, "Netlify'dan Cloudflare'e taşıma" bölümündedir. Taşıma bitene kadar canlı alan adı
Netlify projesi `ceylanogretmen`'i gösterir; `netlify.toml` ve `netlify/` o yüzden henüz silinmedi.

- `index.html`: ana sayfa (oyun kartları, oyun çerçevesi). Oyunlar `oyunlar/` klasöründen yüklenir.
- `yonetim/index.html`: öğretmen paneli (e-posta ile giriş kodu, oyun gizleme, duyurular).
- `worker/`: panelin API'si (Cloudflare Worker). Netlify işlevlerinin (`netlify/functions/`) birebir karşılığıdır;
  yollar, gövdeler, çerez ve anahtarlar aynıdır. `worker/index.mjs` yönlendirici; `worker/islevler/`:
  `ayarlar` (GET /api/ayarlar), `giris-kod` (POST /api/giris/kod, Resend ile e-posta), `giris-dogrula`
  (POST /api/giris/dogrula, HMAC imzalı 7 günlük oturum çerezi), `yonetim` (GET/POST /api/yonetim). Ortak kod `worker/ortak.mjs`.
- Ders föyleri (1 Aralık 2026): öğretmen panelden PDF yükler (`yonetim/index.html` › "Yeni ders föyü"; ilk sayfa önizlemesi
  tarayıcıda pdf.js ile çizilir). API `worker/islevler/foyler.mjs`: `GET /api/foyler`, `GET /api/foy/<id>.pdf|.kapak`,
  `/api/yonetim/foyler` (oturum: yükle, gizle, düzenle, sırala, sil). Dosyalar KV'de (`foyler`, `foy-pdf:<id>`, `foy-kapak:<id>`;
  PDF en fazla 20 MB). `/foyler/` sayfası listeyi API'den çizer.
- Ayarlar Cloudflare KV ad alanı `ceylanogretmen-site-ayarlari`'ndadır (bağlama `AYARLAR`; anahtarlar `ayarlar`, `giris-durum`).
  Netlify Blobs `site-ayarlari` deposunun karşılığıdır; ikisi de "sonunda tutarlı" (eventual) çalışır.
- Gizli değerler depoya yazılmaz; Cloudflare › Workers & Pages › `ceylanogretmen` › Settings › Variables and Secrets:
  `RESEND_API_KEY`, `MAIL_FROM`, `ADMIN_EMAIL`, `OTURUM_SIRRI`. `OTURUM_SIRRI` değişirse açık panel oturumları kapanır, başka etkisi yoktur.
- `_headers`: statik dosyalara HSTS başlığı (Netlify'ın verdiğiyle aynı). `.assetsignore`: yayına girmeyen dosyalar
  (`worker/`, `netlify/`, `kaynak/`, `araclar/`, ayar dosyaları). Yeni bir site dışı klasör eklenirse buraya da yazılır.

Görünürlük (28 Kasım 2026):
- Her oyun `oyunlar/<id>.html` ayrı dosyasıdır; ana sayfa (~30 KB) oyunu yalnız açılınca iframe'e yükler.
  Oyun dosyalarında `noindex` ve tanıtım sayfasına kanonik bağ vardır. Cloudflare `.html` uzantısız adrese 307 ile yönlendirir
  (`/oyunlar/hece.html` → `/oyunlar/hece`); çerçeve bunu kendiliğinden izler.
- `oyun/<slug>/`: Google için oyun tanıtım sayfaları (ne öğretir, nasıl oynanır, Oyna düğmesi, LearningResource
  yapılandırılmış verisi). Panelden gizlenen oyunun sayfasında "Oyna" yerine "kapalı" yazar.
- `oyunlar.json` oyun bilgilerinin tek kaynağıdır; `python3 araclar/site-derle.py` oyun dosyalarını depodaki
  kaynaklardan günceller, tanıtım sayfalarını, `sitemap.xml` ve `robots.txt`'yi yazar.
- `favicon.ico`, `simge/`, `site.webmanifest`, `gorsel/og-*.jpg` (paylaşım görselleri).
- Search Console doğrulama etiketi ana sayfada `<!--__GOOGLE_DOGRULAMA__-->` yerine konur.

## Sınama

`node araclar/api-sina.mjs` (bu klasörden, ~70 sn): `wrangler dev`'i boş bir KV ile başlatır, sahte bir Resend sunucusu açar;
statik dosyaları, yayına girmemesi gereken dosyaları, HSTS'yi ve panel API'sinin tamamını (kod gönderme, 60 sn bekleme,
5 yanlış deneme sınırı, tek kullanımlık kod, çerez imzası, oyun gizleme, duyurular, çıkış) dener. 1 Aralık 2026: 79/79 (föyler dahil; Windows'ta da çalışır).

## Yayın (Cloudflare)

Bu bulut ortamından `wrangler deploy` **dosya yükleme adımında 401 alır**: ortamın vekil sunucusu Cloudflare isteklerine kendi
hesap anahtarını koyar, Cloudflare ise dosya yüklemede o oturuma özel geçici anahtar (JWT) ister. Bu yüzden yayın, dwgofficezip-web'de
olduğu gibi **Workers Builds** ile Cloudflare'in kendi sunucusunda yapılır (her `main` gönderiminde kendiliğinden):

- Kök klasör (Root directory): `ceylanogretmen-site`
- Derleme komutu (Build command): boş
- Dağıtım komutu (Deploy command): `npx --yes wrangler@4.152.0 deploy`
- Üretim dışı dallar: `npx --yes wrangler@4.152.0 versions upload`
- Üretim dalı: `main`

Kendi bilgisayarınızdan elle yayın da olur (bu klasörden, Cloudflare'e giriş yapmış olarak): `npx --yes wrangler@4.152.0 deploy`.

Gizli değerler, alan adları ve bölge kuralları wrangler'ın dışında, Cloudflare API'si ya da panelinden yönetilir; yayın onlara dokunmaz.

## Netlify'dan Cloudflare'e taşıma (30 Kasım 2026)

Yapılanlar:
- Worker kodu, KV ad alanı (`17c1e679…`), `wrangler.jsonc`, `_headers`, `.assetsignore`, yerel sınama (56/56).
- Canlı Netlify verisi (30 Kasım 2026, `/api/ayarlar`): yalnız "hece" oyunu gizli, yayında duyuru yok.

Kalan adımlar (sırasıyla):
1. Bu dal `main`'e birleşir.
2. Workers Builds bağlanır (yukarıdaki ayarlarla; Worker adı `ceylanogretmen`, `wrangler.jsonc` › `name` ile aynı olmalı).
3. Gizli değerler girilir; KV'ye canlı ayarlar yazılır; deneme adresi `https://ceylanogretmen.mahmuttari.workers.dev` sınanır.
4. DNS geçişi: `www.ceylanogretmen.com` ve `ceylanogretmen.com` Worker'a Custom Domain olarak bağlanır (şu an ikisi de
   DNS-only CNAME → `ceylanogretmen.netlify.app`); Redirect Rule: `ceylanogretmen.com/*` → `https://www.ceylanogretmen.com/${path}` (301,
   sorgu korunur); Always Use HTTPS açılır. Resend kayıtlarına (`send`, `rsend`, `resend._domainkey`) dokunulmaz.
5. Bir hafta sorunsuz çalışınca Netlify projesi silinir, `netlify.toml`, `netlify/` ve `@netlify/blobs` depodan çıkarılır.

Geri dönüş (4. adımdan sonra sorun çıkarsa): iki Custom Domain kaldırılır, iki CNAME (`ceylanogretmen.netlify.app`, DNS-only)
yeniden eklenir. Netlify projesi 5. adıma kadar yerinde durduğu için site birkaç dakikada eski hâline döner.
