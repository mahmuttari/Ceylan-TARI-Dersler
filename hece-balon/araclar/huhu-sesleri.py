#!/usr/bin/env python3
"""Hece Balonları: Huhu Yolu uygulamasındaki hazır ElevenLabs kayıtlarını ("Deniz - Warm Turkish Storyteller")
oyunun ses klasörüne alır.

Huhu Yolu deposunda (mahmuttari/huhu-yolu-app) sesler/tts/s*/zaman.jsonl her kaydın metnini ve dosya özetini
tutar; dosya sesler/tts/<sınıf>/<özet>.mp3'tür. Bu betik oyunun kelimelerini ve yönergelerini o dizinde arar,
bulduklarını kaynak/ses/<anahtar>.mp3 olarak kopyalar ve kaynak/ses/liste.json'a yazar. Bulunamayan metinler
oyunda cihazın Türkçe sesiyle okunur (araclar/seslendir.py ElevenLabs ile tamamlayana kadar).

    python3 araclar/huhu-sesleri.py /home/user/huhu-yolu-app
"""
import glob, json, re, shutil, sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
SES = KOK / 'kaynak' / 'ses'

# Yönergeler: oyunun anahtarı -> Huhu Yolu'ndaki kaydın metni (birebir)
YONERGE = {
    'y_dogru_1': 'Harika!', 'y_dogru_2': 'Çok güzel!', 'y_dogru_3': 'Tam isabet!', 'y_dogru_4': 'Bravo!',
    'y_dogru_5': 'Süpersin!', 'y_dogru_6': 'Aferin sana!',
    'y_yanlis_1': 'Hadi bir daha dene!', 'y_yanlis_2': 'Bir daha dene, yapabilirsin!',
    'y_yasasin': 'Yaşasın!',
    'y_bitis_tam': 'Tebrikler, bütün heceleri eksiksiz ve tertemiz tamamladın!',
}


def sade(t):
    return re.sub(r'[^\wçğıöşü ]', '', t.replace('I', 'ı').replace('İ', 'i').lower()).strip()


def main():
    huhu = Path(sys.argv[1] if len(sys.argv) > 1 else '/home/user/huhu-yolu-app')
    dizin, birebir = {}, {}
    for f in glob.glob(str(huhu / 'sesler' / 'tts' / 's*' / 'zaman.jsonl')):
        sinif = Path(f).parent.name
        for satir in open(f, encoding='utf-8'):
            try:
                j = json.loads(satir)
            except ValueError:
                continue
            yol = huhu / 'sesler' / 'tts' / sinif / f"{j['h']}.mp3"
            if yol.exists():
                birebir.setdefault(j['t'], yol)
                dizin.setdefault(sade(j['t']), (j['t'], yol))
    icerik = json.loads((KOK / 'kaynak' / 'icerik.json').read_text(encoding='utf-8'))
    SES.mkdir(parents=True, exist_ok=True)
    liste_yol = SES / 'liste.json'
    liste = json.loads(liste_yol.read_text(encoding='utf-8')) if liste_yol.exists() else {}
    bulunan, yok = [], []
    istek = {f"k_{o['id']}": o['eksik'] for b in icerik['bolumler'] for o in b['ogeler']}
    for k, metin in istek.items():
        m = dizin.get(sade(metin))
        if m:
            shutil.copyfile(m[1], SES / f'{k}.mp3')
            liste[k] = {'hedef': metin, 'kaynak': 'huhu-yolu (ElevenLabs, Deniz)', 'okunan': m[0], 'gecti': True}
            bulunan.append(k)
        else:
            yok.append(f'{k}:{metin}')
    for k, metin in YONERGE.items():
        yol = birebir.get(metin)
        if yol:
            shutil.copyfile(yol, SES / f'{k}.mp3')
            liste[k] = {'hedef': metin, 'kaynak': 'huhu-yolu (ElevenLabs, Deniz)', 'okunan': metin, 'gecti': True}
            bulunan.append(k)
        else:
            yok.append(f'{k}:{metin}')
    liste_yol.write_text(json.dumps(liste, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'Huhu Yolu kaydı alınan: {len(bulunan)}; bulunamayan: {len(yok)} {yok}')


if __name__ == '__main__':
    main()
