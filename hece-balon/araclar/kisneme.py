#!/usr/bin/env python3
"""At kişnemesi: kayıt değil, sentez (lisans sorunu yok). kaynak/ses-efekt/kisneme.mp3 üretir.

Gerçek kişnemenin yapısı (Briefer ve ark. 2015, BMC Biology): iki temel frekans — yüksek F0 (~0,8-1,5 kHz)
ve alçak G0 (~0,3-0,5 kHz). Ses önce yükselir, sonra hızlı frekans titreşimiyle (~8-14 Hz) "hi-hi-hi" diye
alçalır, sonu burun hırıltısıyla biter.

    python3 araclar/kisneme.py
"""
import subprocess, tempfile, wave
from pathlib import Path
import numpy as np

SR = 44100
KOK = Path(__file__).resolve().parent.parent
rng = np.random.default_rng(7)


def egri(t, noktalar):
    x, y = zip(*noktalar)
    return np.interp(t, x, y)


def ses(sure=1.45):
    t = np.arange(int(SR * sure)) / SR
    # yüksek temel frekans: yükseliş, tepe, titreyerek alçalış
    f0 = egri(t, [(0, 620), (.12, 1050), (.30, 1350), (.45, 1250), (.80, 900), (1.10, 640), (1.30, 520)])
    tit_hz = egri(t, [(0, 6), (.3, 9), (.6, 12), (1.0, 10), (1.3, 8)])
    tit_der = egri(t, [(0, .02), (.3, .05), (.55, .11), (1.0, .16), (1.3, .18)])
    faz_t = 2 * np.pi * np.cumsum(tit_hz) / SR
    f = f0 * (1 + tit_der * np.sin(faz_t))
    faz = 2 * np.pi * np.cumsum(f) / SR
    y = np.zeros_like(t)
    for k in range(1, 9):
        y += np.sin(k * faz + k * .7) * (0.9 ** (k - 1)) / k ** .55
    # alçak ikinci temel (G0)
    g0 = egri(t, [(0, 380), (.35, 470), (.8, 360), (1.3, 280)])
    faz_g = 2 * np.pi * np.cumsum(g0 * (1 + .06 * np.sin(faz_t * 1.0))) / SR
    g = sum(np.sin(k * faz_g) / k for k in range(1, 6)) * .35
    # titreşime eşlik eden genlik nabzı ("hi-hi-hi")
    nabiz_der = egri(t, [(0, 0), (.45, .15), (.7, .55), (1.3, .75)])
    nabiz = 1 - nabiz_der * (.5 - .5 * np.cos(faz_t))
    zarf = egri(t, [(0, 0), (.04, .8), (.25, 1), (.9, .9), (1.2, .55), (1.38, 0), (sure, 0)])
    nefes = rng.standard_normal(len(t)) * .08 * zarf
    v = (y + g) * nabiz * zarf + nefes
    # sonda burun hırıltısı (filtreli gürültü)
    h0, h1 = int(1.25 * SR), int(sure * SR)
    n = rng.standard_normal(h1 - h0)
    n = np.convolve(n, np.ones(18) / 18, mode='same')  # kaba alçak geçiren
    tz = np.linspace(0, 1, h1 - h0)
    v[h0:h1] += n * np.sin(np.pi * tz) ** .7 * 1.6
    v /= np.max(np.abs(v)) * 1.12
    return v


def main():
    v = ses()
    hedef = KOK / 'kaynak' / 'ses-efekt' / 'kisneme.mp3'
    hedef.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        w = Path(d) / 'k.wav'
        with wave.open(str(w), 'wb') as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
            f.writeframes((v * 32767).astype('<i2').tobytes())
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(w), '-b:a', '64k', str(hedef)], check=True)
    print(hedef, hedef.stat().st_size, 'bayt')


if __name__ == '__main__':
    main()
