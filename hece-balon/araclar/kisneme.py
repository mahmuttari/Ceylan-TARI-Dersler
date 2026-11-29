#!/usr/bin/env python3
"""YEDEK — oyunda artık öğretmenin verdiği gerçek kayıt kullanılıyor (README). Bu betik çalıştırılırsa
kaynak/ses-efekt/kisneme.mp3 üzerine yazar.

At kişnemesi: kayıt değil, sentez (lisans gerekmez). Çocuklar için çizgi film tadında, tatlı bir "hi-hi-hi-hiii".

Yapı: ayrı ayrı duyulan, perdesi basamak basamak inen kısa "hi" heceleri (her biri hafif titreşimli ve sonunda
aşağı kayar), yuvarlak tını (az harmonik, 1-2 kHz civarında yumuşak formant), en sonda kısa, sevimli bir
dudak pırpırı ("prrr"). Sert gürültü ve hırıltı yok.

    python3 araclar/kisneme.py            # kaynak/ses-efekt/kisneme.mp3 (oyundaki)
    python3 araclar/kisneme.py --hepsi D  # üç çeşidi D klasörüne yazar (dinleyip seçmek için)
"""
import argparse, subprocess, tempfile, wave
from pathlib import Path
import numpy as np

SR = 44100
KOK = Path(__file__).resolve().parent.parent

# çeşit: (hece perdeleri Hz, hece süreleri sn, titreşim derinliği, parlaklık, pırpır var mı)
CESIT = {
    'a': ([1180, 1320, 1240, 1120, 1000, 880, 760], [.17, .09, .085, .085, .09, .10, .26], .035, .5, True),
    'b': ([980, 1100, 1040, 940, 840, 720], [.15, .085, .085, .09, .10, .24], .03, .4, True),
    'c': ([1400, 1550, 1450, 1300, 1150, 1000, 880, 780], [.16, .075, .07, .07, .075, .08, .09, .24], .045, .6, False),
}


def hece(f, sure, tit, parlak, son):
    n = int(SR * sure); t = np.arange(n) / SR; u = t / sure
    kay = 1 - (.16 if son else .07) * u ** 1.6                       # her hece sonunda aşağı kayar
    ff = f * kay * (1 + tit * np.sin(2 * np.pi * (11 if son else 7) * t))
    faz = 2 * np.pi * np.cumsum(ff) / SR
    y = np.sin(faz) + parlak * .45 * np.sin(2 * faz + .3) + parlak * .2 * np.sin(3 * faz + .9) + .06 * np.sin(4 * faz)
    a, r = .018, (.09 if son else .035)
    zarf = np.clip(t / a, 0, 1) * np.clip((sure - t) / r, 0, 1)
    zarf = zarf ** .8 * (1 - .25 * u if not son else 1 - .5 * u)
    return y * zarf


def pirpir():
    n = int(SR * .3); t = np.arange(n) / SR; u = t / .3
    f = 150 - 40 * u
    faz = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(faz) + .5 * np.sin(2 * faz) + .25 * np.sin(3 * faz)
    am = .5 + .5 * np.sin(2 * np.pi * 26 * t)                       # dudak pırpırı
    return y * am * np.sin(np.pi * u) ** .8 * .35


def ses(cesit):
    perde, sure, tit, parlak, pir = CESIT[cesit]
    parca = []
    for i, (f, s) in enumerate(zip(perde, sure)):
        parca.append(hece(f, s, tit, parlak, i == len(perde) - 1))
        parca.append(np.zeros(int(SR * (.012 if i < len(perde) - 2 else .02))))
    if pir:
        parca += [np.zeros(int(SR * .05)), pirpir()]
    v = np.concatenate(parca + [np.zeros(int(SR * .05))])
    # hafif oda yankısı: sesi yumuşatır, "çizgi film" sıcaklığı verir
    yank = np.zeros_like(v)
    for gecik, kaz in ((.023, .22), (.041, .14), (.067, .08)):
        k = int(SR * gecik); yank[k:] += v[:-k] * kaz
    v = v + yank
    return v / np.max(np.abs(v)) * .85


def yaz(v, hedef):
    hedef.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        w = Path(d) / 'k.wav'
        with wave.open(str(w), 'wb') as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
            f.writeframes((v * 32767).astype('<i2').tobytes())
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(w), '-b:a', '64k', str(hedef)], check=True)
    print(hedef, f'{len(v) / SR:.2f} sn')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--hepsi'); ap.add_argument('--cesit', default='a')
    a = ap.parse_args()
    if a.hepsi:
        for c in CESIT: yaz(ses(c), Path(a.hepsi) / f'kisneme-{c}.mp3')
    else:
        yaz(ses(a.cesit), KOK / 'kaynak' / 'ses-efekt' / 'kisneme.mp3')


if __name__ == '__main__':
    main()
