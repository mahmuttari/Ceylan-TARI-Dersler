#!/usr/bin/env python3
"""Hece Balonları: kaynak/ klasöründen tek dosyalık hece-balon/index.html üretir.

Gömülenler: kaynak/sablon.html, kaynak/icerik.json, kaynak/gorsel/*.webp ve olcu.json, kaynak/ses/*.mp3,
kaynak/ses-efekt/*.mp3 (at kişnemesi kaydı),
okul yazı tipi (dersler/1i-vur-balon-avi.html içindeki OkulHarf), alkış kaydı (n-harfi-akvaryum içindeki
kamu malı "Clapping hurray"). Önce içerik denetimi (araclar/denetle.py) çalışır; hata varsa derlenmez.

    python3 araclar/derle.py
"""
import base64, json, re, subprocess, sys
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
DEPO = KOK.parent
K = KOK / 'kaynak'


def b64(p):
    return base64.b64encode(Path(p).read_bytes()).decode()


def main():
    d = subprocess.run([sys.executable, str(KOK / 'araclar' / 'denetle.py'), str(K / 'icerik.json')], capture_output=True, text=True)
    if 'SONUÇ: TEMİZ' not in d.stdout:
        print(d.stdout[-2000:], d.stderr[-2000:]); sys.exit('İçerik denetimi geçmedi; derlenmedi.')

    icerik = json.loads((K / 'icerik.json').read_text(encoding='utf-8'))
    olcu = json.loads((K / 'gorsel' / 'olcu.json').read_text(encoding='utf-8'))
    dosyalar = {'arka': 'arka', 'balon': 'balon', 'ok': 'ok', 'okcuHazir': 'okcu-hazir', 'okcuGer1': 'okcu-ger1',
                'okcuGer2': 'okcu-ger2', 'okcuBirak': 'okcu-birak', 'okcuOn': 'okcu-on',
                'atDur': 'at-dur', 'atSahlan': 'at-sahlan'}
    gorsel = {ad: 'data:image/webp;base64,' + b64(K / 'gorsel' / f'{dosya}.webp') for ad, dosya in dosyalar.items()}

    liste = json.loads((K / 'ses' / 'liste.json').read_text(encoding='utf-8'))
    # Yalnız konuşma tanıma doğrulamasından geçen kayıtlar gömülür; geçmeyen kelime kaydı yerine oyun yalnız cümleyi okur.
    ses = {k: b64(K / 'ses' / f'{k}.mp3') for k in sorted(liste) if liste[k].get('gecti') and (K / 'ses' / f'{k}.mp3').exists()}
    # Kaydı olmayan sözler oyunda cihazın Türkçe sesiyle okunur; metinleri buradan gider.
    metin = {'c_' + o['id']: o['cumle'] for b in icerik['bolumler'] for o in b['ogeler']}
    y = icerik['yonergeler']
    metin.update({'y_baslangic': y['baslangic'], 'y_anetil': 'Birinci bölüm: Anetil harfleri!',
                  'y_okurim': 'İkinci bölüm: Okurım harfleri!', 'y_karisik': 'Karışık bölüm: iki grup birlikte!',
                  'y_tebrikler': 'Tebrikler!', 'y_caliskan': 'Sen çok çalışkan bir öğrencisin.'})
    cihaz = sorted(k for k in metin if k not in ses)
    # Ses efektleri (konuşma değil): at kişnemesi (öğretmenin verdiği kayıt; kaynağı kaynak/ses-efekt-kaynak/)
    efekt_ses = {p.stem: b64(p) for p in sorted((K / 'ses-efekt').glob('*.mp3'))}

    balon = (DEPO / 'dersler' / '1i-vur-balon-avi.html').read_text(encoding='utf-8')
    m = re.search(r'var F=(\[\[.*?\]\]);', balon, re.S)
    font = json.loads(m.group(1)) if m else []
    akv = (DEPO / 'n-harfi-akvaryum' / 'index.html').read_text(encoding='utf-8')
    m = re.search(r'const APPLAUSE_SRC = "(data:audio/[^"]+)"', akv)
    alkis = m.group(1) if m else None
    kalabalik = K / 'ses-efekt-alkis' / 'alkis.mp3'      # öğretmenin alkışından türetilen kalabalık alkış
    if kalabalik.exists():
        alkis = 'data:audio/mpeg;base64,' + b64(kalabalik)

    veri = {
        'icerik': icerik, 'gorsel': gorsel,
        'okcu': olcu['okcu'], 'at': olcu['at'], 'efektSes': efekt_ses,
        'balonGovde': olcu['balonGovde'], 'okOran': olcu['okOran'],
        'ses': ses, 'metin': metin, 'alkis': alkis, 'font': font,
    }
    js = 'window.VERI=' + json.dumps(veri, ensure_ascii=False, separators=(',', ':')) + ';'
    js = js.replace('</', '<\\/')          # gömülü veride </script> kapanmasın
    sablon = (K / 'sablon.html').read_text(encoding='utf-8')
    assert sablon.count('/*__VERI__*/') == 1
    cikti = sablon.replace('/*__VERI__*/', js)
    (KOK / 'index.html').write_text(cikti, encoding='utf-8')
    print(f'index.html: {len(cikti.encode()) / 1024:.0f} KB; {len(ses)} kayıt, cihaz sesiyle okunacak {len(cihaz)} söz, {len(font)} yazı tipi ağırlığı, alkış: {"var" if alkis else "YOK"}')
    gecmeyen = [k for k, v in liste.items() if not v.get('gecti')]
    if gecmeyen:
        print('Gömülmeyen (doğrulamadan geçmeyen) kayıtlar:', gecmeyen)


if __name__ == '__main__':
    main()
