# 🎬 Tanıtım videosu (60 sn)

`ceylanogretmen-tanitim.mp4`: 1920×1080, 30 kare/sn, -16 LUFS. Açılış kartı, beş oyunun gerçek oynanışı
(ANETİL, A Harfi Avı, N Harfi Akvaryumu, Sayıyı Vur, Hece Balonları), kapanış kartı (adres, ücretsiz, kayıt yok).

- **Görüntü:** Oyunlar tarayıcıda otomatik ve doğru oynatılıp kaydedilir (`kaydet.mjs` + `senaryolar.mjs`).
  Kartlar HTML/CSS animasyonu (`kartlar/`, `kaydet-kart.mjs`), oyun adı etiketleri `etiket.mjs`.
- **Ses:** Seslendirme ElevenLabs "Deniz" (`seslendir.py`, `ses/`); müzik ElevenLabs müzik üreticisi, sözsüz
  (`muzik/muzik.mp3`); konuşma sırasında müzik kendiliğinden kısılır. Sayıyı Vur bölümünde oyunun kendi sesi
  duyulur: vurulan sayılar ("Bir!", "İki!" …) ve kuş cıvıltısı, kayıt sırasında yazılan zamanlarda.
- Sihirbazın Şapkası öğretmenin isteğiyle videoda yok.

```sh
cd ceylanogretmen-site && python3 -m http.server 8765 &      # oyunlar
cd .. && python3 -m http.server 8766 &                       # kartlar
for o in anetil a-harfi n-harfi hece-balon; do node tanitim/kaydet.mjs $o 10; done
node tanitim/kaydet.mjs balon 13.5
node tanitim/kaydet-kart.mjs giris 5.6 && node tanitim/kaydet-kart.mjs kapanis 10.2
node tanitim/etiket.mjs && python3 tanitim/birlestir.py
```
