# 🤠 Hece Balonları (ANETİL / OKURIM)

1. sınıf ilk okuma-yazma oyunu (Türkiye Yüzyılı Maarif Modeli ses grupları: 1. grup **A N E T İ L**,
2. grup **O K U R I M**).

## Nasıl oynanır

- Gökyüzünden hece yazılı balonlar iner; uzaktayken küçük, yaklaştıkça büyür.
- Sol alt köşede, hafif çapraz duran bir kovboy çocuk oyuncak yay ve vantuz uçlu okla nişan alır. Ekrana
  dokunulunca yayı gerer (hedef alçaksa düz, yüksekse yukarı gerilmiş kare; aradaki açıyı gövdesini hafifçe
  yatırarak kapatır), parmak kalkınca oku bırakır. Ok dokunulan balona gider, aradaki balonların önünden geçer.
  Attıktan kısa süre sonra yavaşça bize dönüp el sallar; oyun başında ve kelime tamamlanınca da bize dönüktür.
- Üstte bir cümle vardır; bir kelimesi eksiktir ve hece kutucukları olarak görünür (ör. "Anne, [na][ne] al.").
  Çocuk eksik kelimenin **hecelerini sırayla** vurur. Doğru hece balondan uçup kutucuğa yerleşir.
- Sağ alt köşede kovboyun atı durur; her doğru hecede sessizce sevinçle zıplar, kelime tamamlanınca şaha
  kalkıp kişner.
- Kelime tamamlanınca (kişneme bitince) kelime, sonra bütün cümle, ara ara da bir tebrik seslendirilir; hiçbir söz
  bir sonrakinin altında kalmaz, sıradaki cümle tebrik bittikten sonra okunur.
- Yanlış hece vurulursa balon sallanır, alttaki şerit aranan heceyi söyler; üst üste iki yanlışta kısa bir
  sesli teşvik gelir. Puan düşmez.
- ⬅ Geri tuşu (ya da Esc) oyunu durdurup bölüm seçimine döner; bölüm seçimindeki "⬅ Oyunlar" sitede oyun
  listesine, tek başına açıldığında ders listesine götürür.
- 🔊 düğmesi cümleyi okur. Giriş ekranında bölüm (ANETİL, OKURIM, KARIŞIK) ve küçük / BÜYÜK harf seçilir.
- Her bölümde 12 cümle; bitince yıldızlı "Tebrikler" ekranı, alkış ve sesli kutlama.

## Kaynaklar

| Yol | İçerik |
|---|---|
| `kaynak/sablon.html` | Oyunun kodu (HTML + CSS + JS); veri `/*__VERI__*/` yerine gömülür |
| `kaynak/icerik.json` | 2 bölüm × 12 cümle: cümle, eksik kelime, heceler, çeldirici heceler, zorluk; sesli yönergeler |
| `kaynak/gorsel/` | Okçu kareleri (hazır, düz gerili, yukarı gerili, bırakmış, önden el sallayan), arka plan, balon (renklendirilmek üzere gri), ok; `olcu.json` vantuz noktaları, ok açıları ve oranlar |
| `kaynak/ses-efekt/` | `kisneme.mp3` (kayıttan işlenmiş; özgünü `kaynak/ses-efekt-kaynak/`) |
| `kaynak/ses/` | Seslendirmeler (`c_*` cümle, `k_*` kelime, `y_*` yönerge) ve `liste.json` (metin, duyulan, doğrulama) |
| `araclar/denetle.py` | İçerik denetimi: harf kısıtı, heceleme, çeldiriciler, sıra |
| `araclar/huhu-sesleri.py` | Huhu Yolu'ndaki hazır ElevenLabs kayıtlarını alır |
| `araclar/seslendir.py` | Eksik kayıtları ElevenLabs (Deniz) ile üretir, konuşma tanımayla doğrular; kredi yetmezse harcamadan durur |
| `araclar/kisneme.py` | Sentez kişneme (yedek; çalıştırılırsa kaydın üzerine yazar) |
| `araclar/derle.py` | Hepsini tek dosyaya (`index.html`) gömer |
| `index.html` | Derlenmiş oyun (elle düzenlenmez) |

## Kim ne yaptı

- **İçerik ve öğretim kurgusu:** Fable (Claude) alt ajanı. Cümleler yalnız o bölümün harfleriyle yazıldı;
  her bölüm tek heceli kelimeyle açılır, açık heceli iki heceliler, kapalı heceliler (el-li, an-ten), en sonda
  üç heceliler gelir. Çeldiriciler tipik karışıklıkları hedefler (na/an, tel/tal, ı/i, o/u).
- **Görseller:** ChatGPT hesabıyla Codex görsel üretimi (okçu kovboyun beş karesi, atın duran ve şaha kalkan karesi,
  arka plan; balon ve ok Balon Avı'ndan).
  Okçu, Codex'e oyuncak okçuluk seti olarak tarif edildi; 40° karesini üretmedi, o açı gövde yatışıyla kapatılır.
- **Sesler:** ElevenLabs "Deniz - Warm Turkish Storyteller" sesi (Huhu Yolu ve Balon Avı ile aynı ses).
  19 kelime ve övgü/teşvik sözleri Huhu Yolu'nun hazır kayıtlarından alındı (`araclar/huhu-sesleri.py`); bütün
  cümleler, kalan 5 kelime ve bölüm yönergeleri 29 Kasım 2026'da ElevenLabs'te üretildi (`araclar/seslendir.py`,
  her kayıt konuşma tanımayla doğrulandı). Tebrik sözleri ElevenLabs'te üretilmez: Ceylan Öğretmen kendi
  kayıtlarını verecek; o zamana kadar bitiş sözü cihazın Türkçe sesiyle okunur. "Okurım" sözünü konuşma tanıma
  "okurum" diye yazıyor (gerçek kelimeye düzeltiyor); son ünlünün ikinci formantı ölçülerek "ı" okunduğu
  doğrulandı. Evren (voxcpm2) denendi, Türkçe telaffuzu yetersiz bulunduğu için kullanılmıyor. Heceler tek başına okunmaz;
  doğru hece neşeli bir çan sesiyle karşılanır. Ok, patlama, çan, yanlış sesleri tarayıcıda üretilir. At kişnemesi gerçek kayıttır (Ceylan Öğretmen'in verdiği;
  özgün dosya `kaynak/ses-efekt-kaynak/kisneme-kayit.m4a`). Baştaki sessizlik kırpıldı, sonu yumuşatıldı, ses
  −1 dB tepeye yükseltildi. `araclar/kisneme.py` sentez yedeğidir, kullanılmıyor. Alkış:
  Wikimedia Commons "Clapping hurray.ogg" (kamu malı, N Harfi Akvaryumu'ndan).
- **Yazı tipi:** OkulHarf (Quicksand / SIL OFL 1.1'den türetilmiş, dik temel harf "a"), Balon Avı'ndan.

## Güncelleme

```sh
python3 araclar/denetle.py kaynak/icerik.json   # içerik değiştiyse
python3 araclar/huhu-sesleri.py ../../huhu-yolu-app   # Huhu Yolu'ndaki hazır kayıtlar
python3 araclar/seslendir.py --kuru              # ElevenLabs'te ne üretileceği ve kaç karakter tutacağı
python3 araclar/seslendir.py                     # eksik kayıtları üret
python3 araclar/derle.py                         # index.html
```
