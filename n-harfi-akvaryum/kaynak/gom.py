#!/usr/bin/env python3
"""N Harfi Akvaryumu: Codex (ChatGPT) ile üretilmiş görselleri hazırlar ve index.html'e gömer.

Akış:
  1. kaynak/ham/ altındaki üretilmiş görseller okunur:
       arka-yatay.webp  geniş ekran su altı arka planı (3:2)
       arka-dikey.webp  telefon (dikey) su altı arka planı (2:3)
       baliklar.webp    3 x 2 balık sprite sayfası (saydam, hepsi sağa bakar)
       canlilar.webp    4 x 2 deniz canlısı sprite sayfası (saydam)
  2. Sprite sayfaları ızgaraya göre kesilir, saydam kenarlar kırpılır, kenardaki
     yarı saydam gölge (alfa < 24) temizlenir, WebP olarak kaynak/gorsel/ altına yazılır.
  3. Her balıkta harfin basılacağı açık renkli oval bulunur; merkezi ve yüksekliği
     (görsel genişliğine oranla) ölçülerle birlikte gömülür. Oyun balığı bu ovale göre
     yerleştirir, böylece harf her türde ovalin ortasına gelir.
  4. index.html içindeki /*GORSEL-BASLA*/ ... /*GORSEL-BITIR*/ bloğu base64 veriyle yenilenir.

Çalıştırma:  python3 n-harfi-akvaryum/kaynak/gom.py
"""
import base64
import io
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

KOK = Path(__file__).resolve().parent
HAM = KOK / 'ham'
GORSEL = KOK / 'gorsel'
HTML = KOK.parent / 'index.html'

BALIKLAR = ['betta', 'japon', 'mavi', 'mor', 'yesil', 'pembe']           # 3 x 2, soldan sağa
CANLILAR = ['ahtapot', 'denizati', 'aksolotl', 'karides',                 # 4 x 2
            'karides-siyah', 'salyangoz', 'denizyildizi', 'istiridye']
KALITE = 85


def temizle(im):
    """Yarı saydam hale/gölgeyi siler, alfa=0 piksellerin rengini sıfırlar."""
    a = np.array(im.convert('RGBA'))
    a[a[:, :, 3] < 24] = 0
    return Image.fromarray(a)


def kirp(im, pay=4):
    kutu = im.getchannel('A').point(lambda v: 255 if v >= 24 else 0).getbbox()
    x0, y0, x1, y1 = kutu
    return im.crop((max(0, x0 - pay), max(0, y0 - pay), min(im.width, x1 + pay), min(im.height, y1 + pay)))


def izgara(im, sutun, satir):
    """Sprite sayfasını parçalara ayırır. Düz ızgara kesimi taşan parçaları (kuyruk, anten)
    yanlış hücreye bırakabildiği için bağlantılı bileşenler kullanılır: her bileşen ağırlık
    merkezinin düştüğü hücreye verilir, her hücre yalnız kendi bileşenlerini taşır."""
    a = np.array(im)
    maske = a[:, :, 3] >= 24
    birlesik = ndimage.binary_dilation(maske, iterations=6)       # ince antenleri gövdeye bağla
    etiket, n = ndimage.label(birlesik)
    hw, hh = im.width / sutun, im.height / satir
    hucre = {}
    for e, (sy, sx) in enumerate(ndimage.center_of_mass(maske, etiket, range(1, n + 1)), start=1):
        if np.isnan(sx):
            continue
        k = min(satir - 1, int(sy // hh)) * sutun + min(sutun - 1, int(sx // hw))
        hucre.setdefault(k, []).append(e)
    for k in range(sutun * satir):
        sec = np.isin(etiket, hucre.get(k, [])) & maske
        b = a.copy()
        b[~sec] = 0
        yield Image.fromarray(b)


def kucult(im, en_uzun):
    o = en_uzun / max(im.size)
    if o < 1:
        im = im.resize((round(im.width * o), round(im.height * o)), Image.LANCZOS)
    return im


def oval_bul(im):
    """Balığın gövdesindeki açık renkli (krem) ovalin sınır kutusu."""
    a = np.array(im).astype(int)
    krem = (a[:, :, 3] > 200) & (a[:, :, 0] > 225) & (a[:, :, 1] > 210) & (a[:, :, 2] > 185)
    etiket, n = ndimage.label(krem)
    if n == 0:
        raise SystemExit('balıkta açık renkli oval bulunamadı')
    boy = ndimage.sum(krem, etiket, range(1, n + 1))
    en_buyuk = int(np.argmax(boy)) + 1
    ys, xs = np.nonzero(etiket == en_buyuk)
    return xs.min(), ys.min(), xs.max(), ys.max()


def webp_yaz(im, ad, kalite=KALITE):
    yol = GORSEL / f'{ad}.webp'
    im.save(yol, 'WEBP', quality=kalite, method=6)
    return yol


def veri_url(yol):
    return 'data:image/webp;base64,' + base64.b64encode(yol.read_bytes()).decode('ascii')


def main():
    GORSEL.mkdir(exist_ok=True)
    olcu = {}
    dosya = {}

    # --- arka planlar ---
    for ad, en in (('arka-yatay', 1600), ('arka-dikey', 1100)):
        im = Image.open(HAM / f'{ad}.webp').convert('RGB')
        im = kucult(im, en)
        dosya[ad] = webp_yaz(im, ad, 82)
        olcu[ad] = {'w': im.width, 'h': im.height}

    # --- balıklar (3 x 2) ---
    sayfa = temizle(Image.open(HAM / 'baliklar.webp'))
    for ad, parca in zip(BALIKLAR, izgara(sayfa, 3, 2)):
        im = kucult(kirp(parca), 320)
        x0, y0, x1, y1 = oval_bul(im)
        dosya['balik-' + ad] = webp_yaz(im, 'balik-' + ad)
        # oranlar görsel genişliğine göre: cx, cy oval merkezi; oh oval yüksekliği; ox0 ovalin sol ucu
        olcu['balik-' + ad] = {
            'w': im.width, 'h': im.height,
            'cx': round(float(x0 + x1) / 2 / im.width, 4), 'cy': round(float(y0 + y1) / 2 / im.width, 4),
            'oh': round(float(y1 - y0) / im.width, 4), 'ox0': round(float(x0) / im.width, 4),
        }

    # --- canlılar (4 x 2) ---
    sayfa = temizle(Image.open(HAM / 'canlilar.webp'))
    for ad, parca in zip(CANLILAR, izgara(sayfa, 4, 2)):
        im = kucult(kirp(parca), 256)
        dosya[ad] = webp_yaz(im, ad)
        olcu[ad] = {'w': im.width, 'h': im.height}

    (GORSEL / 'olcu.json').write_text(json.dumps(olcu, ensure_ascii=False, indent=1), encoding='utf-8')

    # --- index.html'e göm ---
    satirlar = ['/*GORSEL-BASLA*/', 'const GORSEL_VERI = {']
    for ad, yol in dosya.items():
        satirlar.append(f'  {json.dumps(ad)}: {json.dumps(veri_url(yol))},')
    satirlar.append('};')
    satirlar.append('const GORSEL_OLCU = ' + json.dumps(olcu, ensure_ascii=False, separators=(',', ':')) + ';')
    satirlar.append('/*GORSEL-BITIR*/')
    blok = '\n'.join(satirlar)

    html = HTML.read_text(encoding='utf-8')
    desen = re.compile(r'/\*GORSEL-BASLA\*/.*?/\*GORSEL-BITIR\*/', re.S)
    if not desen.search(html):
        raise SystemExit('index.html içinde /*GORSEL-BASLA*/ ... /*GORSEL-BITIR*/ bloğu yok')
    html = desen.sub(lambda _: blok, html, count=1)
    HTML.write_text(html, encoding='utf-8')

    toplam = sum(p.stat().st_size for p in dosya.values())
    print(f'{len(dosya)} görsel gömüldü, toplam {toplam / 1024:.0f} KB (base64 öncesi)')
    for ad, o in olcu.items():
        print(f'  {ad:16s} {o}')


if __name__ == '__main__':
    main()
