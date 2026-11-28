# 🤠 Hece Balonları (ANETİL / OKURIM)

1. sınıf ilk okuma-yazma oyunu (Türkiye Yüzyılı Maarif Modeli ses grupları: 1. grup **A N E T İ L**,
2. grup **O K U R I M**).

## Nasıl oynanır

- Gökyüzünden hece yazılı balonlar iner; uzaktayken küçük, yaklaştıkça büyür.
- Ekranın önünde bir kovboy çocuk durur. Ekrana dokunulunca arkasını döner ve dokunulan yere yayıyla ok
  atar; hedef sağdaysa sağa, soldaysa sola nişan alır. Oku attıktan kısa süre sonra yavaşça bize dönüp el
  sallar (oyun başında ve kelime tamamlanınca da bize dönüktür).
- Üstte bir cümle vardır; bir kelimesi eksiktir ve hece kutucukları olarak görünür (ör. "Anne, [na][ne] al.").
  Çocuk eksik kelimenin **hecelerini sırayla** vurur. Doğru hece balondan uçup kutucuğa yerleşir.
- Kelime tamamlanınca kelime, sonra bütün cümle seslendirilir; sıradaki cümleye geçilir.
- Yanlış hece vurulursa balon sallanır, alttaki şerit aranan heceyi söyler; üst üste iki yanlışta kısa bir
  sesli teşvik gelir. Puan düşmez.
- 🔊 düğmesi cümleyi okur. Giriş ekranında bölüm (ANETİL, OKURIM, KARIŞIK) ve küçük / BÜYÜK harf seçilir.
- Her bölümde 12 cümle; bitince yıldızlı "Tebrikler" ekranı, alkış ve sesli kutlama.

## Kaynaklar

| Yol | İçerik |
|---|---|
| `kaynak/sablon.html` | Oyunun kodu (HTML + CSS + JS); veri `/*__VERI__*/` yerine gömülür |
| `kaynak/icerik.json` | 2 bölüm × 12 cümle: cümle, eksik kelime, heceler, çeldirici heceler, zorluk; sesli yönergeler |
| `kaynak/gorsel/` | Kovboy (arkadan okçu duruşu; önden el sallayan), arka plan, balon (renklendirilmek üzere gri), ok; `olcu.json` el noktaları ve oranlar |
| `kaynak/ses/` | Seslendirmeler (`c_*` cümle, `k_*` kelime, `y_*` yönerge) ve `liste.json` (metin, duyulan, doğrulama) |
| `araclar/denetle.py` | İçerik denetimi: harf kısıtı, heceleme, çeldiriciler, sıra |
| `araclar/seslendir.py` | Evren ile seslendirme ve konuşma tanımayla doğrulama |
| `araclar/derle.py` | Hepsini tek dosyaya (`index.html`) gömer |
| `index.html` | Derlenmiş oyun (elle düzenlenmez) |

## Kim ne yaptı

- **İçerik ve öğretim kurgusu:** Fable (Claude) alt ajanı. Cümleler yalnız o bölümün harfleriyle yazıldı;
  her bölüm tek heceli kelimeyle açılır, açık heceli iki heceliler, kapalı heceliler (el-li, an-ten), en sonda
  üç heceliler gelir. Çeldiriciler tipik karışıklıkları hedefler (na/an, tel/tal, ı/i, o/u).
- **Görseller:** ChatGPT hesabıyla Codex görsel üretimi (kovboy arkadan ve önden, arka plan; balon ve ok Balon Avı'ndan).
  Codex yay görseli üretmeyi reddettiği için yay ve kiriş kodla çizilir.
- **Sesler:** Evren `voxcpm2` (kadın sesi "nova"); her kayıt Evren `qwen3-asr` ile yazıya dökülüp metinle
  karşılaştırıldı. Tek hece seslendirmesi güvenilir çıkmadığı için heceler okunmaz; doğru hece neşeli bir
  çan sesiyle karşılanır. Ok, patlama, çan, yanlış sesleri tarayıcıda üretilir. Alkış: Wikimedia Commons
  "Clapping hurray.ogg" (kamu malı, N Harfi Akvaryumu'ndan). Suno ve ElevenLabs kredisi yetmediği için
  kullanılmadı.
- **Yazı tipi:** OkulHarf (Quicksand / SIL OFL 1.1'den türetilmiş, dik temel harf "a"), Balon Avı'ndan.

## Güncelleme

```sh
python3 araclar/denetle.py kaynak/icerik.json   # içerik değiştiyse
python3 araclar/seslendir.py                     # yalnız metni değişen kayıtlar yeniden üretilir
python3 araclar/derle.py                         # index.html
```
