# Ceylan-TARI-Dersler

Sınıf Öğretmeni Ceylan Tarı'nın sınıf etkinlikleri.

## Dersler

| Ders | Konu | Dosya |
| --- | --- | --- |
| 🔎 A Harfi Bulma Oyunu | A / a harfini bulma | [dersler/a-harfi-bulma-oyunu.html](dersler/a-harfi-bulma-oyunu.html) |
| 🐠 N Harfi Akvaryumu | N / n harfini tanıma, büyük–küçük harf ayrımı | [n-harfi-akvaryum/index.html](n-harfi-akvaryum/index.html) |
| 🎩 Sihirbazın Şapkası | Öğrenilen harflerle hece okuma, 1 ve 2 sayıları | [hece-sihirbaz/index.html](hece-sihirbaz/index.html) |
| 🏹 Sayıyı Vur! Balon Avı | 1'den 20'ye kadar sayıları tanıma | [dersler/1i-vur-balon-avi.html](dersler/1i-vur-balon-avi.html) |
| 🤠 Anetil-Okurım (hece balonları) | ANETİL / OKURIM harfleriyle hece okuma, cümle tamamlama | [hece-balon/index.html](hece-balon/index.html) |

Her ders tek bir HTML dosyasıdır; yazı tipi ve sesler dosyanın içine gömülüdür, internet olmadan da çalışır.
Ana sayfa (`index.html`) tüm dersleri listeler.

### N Harfi Akvaryumu

Akvaryumda yüzen rengarenk balıkların üzerinde harfler vardır. Olta su üstünde
bekler; öğrenci ekrana basılı tutarak (fare veya parmakla) kancayı suya indirir.
Parmak basılıyken kanca balığa takılmaz; kanca balığın üstündeyken parmak
bırakılınca balık takılır ve olta onu kendiliğinden su yüzeyine çeker. Balık
yoksa kanca su üstüne geri çıkar.

- Akvaryumda 20 balık yüzer (beta, japon balığı ve çatal kuyruklu türler); dipte salyangozlar, denizyıldızı ve midye, suda oltaya takılmayan deniz atları, karidesler (biri büyük ve siyah), küçük turuncu bir ahtapot ve pembe solungaçlı beyaz bir aksolotl vardır; balık dışında hiçbir canlı oltaya takılmaz; hem **büyük N** hem **küçük n** balıkları doğrudur.
- Balıklar ara sıra kendiliğinden hızlanır; kanca yaklaşınca bazen ürküp kaçar; takılan balık ara sıra yarı yolda kurtulur.
- Doğru balık yakalanınca su sıçrama ve baloncuk sesi gelir, o harfin sayacı 1 artar.
- Yanlış harfli balık (M, m, U, u, H, h, V, Z) yakalanırsa "yanlış" sesi gelir, büyük olan sayaçtan 1 düşer ve balık suya geri düşer. Ekranda yazılı uyarı çıkmaz.
- Hedef 15 büyük N ve 15 küçük n (toplam 30). Bir harf tamamlanınca yeni balıklar diğer harften gelir. İkisi de dolunca "Tebrikler" ekranı gösterilir ve alkış/tezahürat kaydı çalar.
- Efekt sesleri tarayıcı içinde üretilir; final alkışı Wikimedia Commons'taki kamu malı "Clapping hurray.ogg" kaydıdır (yükleyen: starlite) ve dosyaya gömülüdür. Sağ alttaki 🔊 düğmesi tüm sesleri kapatır.

### Sihirbazın Şapkası (Hece Okuma)

Palyaço yüzlü, uzun şapkalı sihirbaz masasındaki şapkadan bir kart çıkarır ve
kaldırdığı eliyle gösterir; öğrenciler heceyi okur, öğretmen "Okudum, Sıradaki"
düğmesine (ya da şapkaya) dokunur, yıldız kazanılır ve yeni kart çıkar.

- Giriş ekranında öğrenilen harfler seçilir (varsayılan: **a** ve **n**). Seçili
  harflerden heceler (An, Na), sesli + hece birleşimleri (Ana) ve iki heceli
  birleşimler (Anan, Nana) ile sözlükteki basit kelimeler otomatik türetilip
  listeye yazılır; öğretmen listeyi elle düzenleyebilir.
- "Küçük harfli halleri de çıksın" ile her öğenin küçük harfli biçimi (an, na…)
  de karışır; "Harfler de tek tek çıksın" ile A, a, N, n gibi tek harfler sorulur.
- "1 ve 2 sayıları da çıksın" (varsayılan açık) ile arada mavi çerçeveli sayı
  kartları çıkar; sayının altında o kadar nokta vardır.
- Hece sayısı 10 / 20 / 30 seçilebilir; hedefe ulaşınca konfeti ve alkış.
- Heceler A Harfi oyunundaki gömülü "OkulHarf" yazı tipiyle (dik temel harfler,
  tek katlı "a") gösterilir.

### Sayıyı Vur! Balon Avı (1–20)

Leylekler içinde sayı yazan balonlar taşır; öğrenci oku geri çekip bırakarak üst
şeritte yazan sayıyı taşıyan balonu vurur. Oyunun aslı "1'i Vur! Balon Avı"dır
(`ceylan-tari/DERSLER-CeylanTARI` deposu); bu sürümde hedef sayı 1'den 20'ye ilerler.

- Oyun başında "1'den 20'ye kadar sayıları vur!" kartı çıkar ve bu cümle
  seslendirilir (ElevenLabs, "Deniz - Warm Turkish Storyteller" sesi, `eleven_v4_turbo`;
  kayıt dosyanın içine gömülüdür). Başlangıç sayısı değiştirilirse kart "5'ten 20'ye…" der, ses çalmaz.
- Hedef sayılar sırayla gelir (1, 2, 3 … 20) ve üst şeritte gösterilir; balonlardaki sayılar
  karışıktır. Hedef vurulunca uyarı çıkmadan sıradaki sayıya geçilir.
- Leylek gövdesi ve ayrı kanat görseli, balon, ok ve güneşli arka plan ChatGPT hesabıyla
  Codex'in görsel üretimiyle çizildi; kanat omuz noktasından sürekli hareketle (açı + dikey ölçek,
  sinüs) çırpar, kare kare değildir. Görseller WebP olarak dosyaya gömülüdür. Balonlar tek bir gri görselden
  sekiz renge boyanır, sayılar kodla yazılır. Codex yay görselini üretmeyi reddettiği için
  yay kod çizimi olarak kaldı. Görsel yüklenemezse eski kod çizimleri kullanılır.
- Sayı değişince uçan balonların sayıları yeni hedefe göre yenilenir. Diğer balonlar
  0–20 arasındadır ve çoğu hedef sayıya yakındır.
- Yanlış balon vurulunca korna sesi gelir ve ❌ sayacı artar; sıra değişmez.
- 20 de vurulunca "Tebrikler" ekranı gelir. Giriş ekranındaki
  "Başlangıç sayısı" ile oyun istenen sayıdan başlatılabilir.

### Anetil-Okurım (hece balonları)

Gökyüzünden hece yazılı balonlar iner; ekranın önünde sırtı dönük bir kovboy çocuk, dokunulan yere ok
atar. Üstteki cümlede bir kelime eksiktir; çocuk o kelimenin hecelerini sırayla vurarak cümleyi tamamlar.
Kaynaklar, araçlar ve ayrıntı: [hece-balon/README.md](hece-balon/README.md).

## Yayın

Site GitHub Pages ile `gh-pages` dalından yayınlanır. `main` dalına her gönderimde
`.github/workflows/pages.yml` iş akışı `main` içeriğini `gh-pages` dalına kopyalar.

- Ana sayfa: https://mahmuttari.github.io/Ceylan-TARI-Dersler/
- A Harfi Bulma Oyunu: https://mahmuttari.github.io/Ceylan-TARI-Dersler/dersler/a-harfi-bulma-oyunu.html
- N Harfi Akvaryumu: https://mahmuttari.github.io/Ceylan-TARI-Dersler/n-harfi-akvaryum/
- Sihirbazın Şapkası: https://mahmuttari.github.io/Ceylan-TARI-Dersler/hece-sihirbaz/
