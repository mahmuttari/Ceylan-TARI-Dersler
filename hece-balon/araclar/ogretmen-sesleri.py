#!/usr/bin/env python3
"""Ceylan Öğretmen'in kendi kayıtları: tebrikler ve kalabalık alkış.

Özgün kayıtlar kaynak/ses-kaynak/ogretmen/*.m4a. Konuşmalar: baştaki/sondaki sessizlik kırpılır (tepe
düzeyinin 35 dB altı sessiz sayılır, 60 ms pay bırakılır), uçlar yumuşatılır, hepsi aynı ortalama yüksekliğe
(-17 dB RMS, tepe en çok -1 dB) getirilir ve kaynak/ses/<anahtar>.mp3 olarak yazılır; liste.json güncellenir.

Kalabalık alkış: tek alkış kaydı 10 kez, her biri farklı hızda (0,80-1,22 kat; hızlanan tizleşir, yavaşlayan
kalınlaşır: farklı eller), farklı gecikmeyle (0-0,4 sn), farklı yükseklikte ve sağa-sola dağıtılarak üst üste
konur; kaynak/ses-efekt-alkis/alkis.mp3 (çift kanal).

    python3 araclar/ogretmen-sesleri.py
"""
import json, subprocess, tempfile, wave
from pathlib import Path
import numpy as np

KOK = Path(__file__).resolve().parent.parent
OZ = KOK / 'kaynak' / 'ses-kaynak' / 'ogretmen'
SES = KOK / 'kaynak' / 'ses'
SR = 44100

KONUSMA = {   # anahtar: (dosya, metin)
    'y_dogru_1': ('aferin-sana-aferin', 'Aferin sana, aferin!'),
    'y_dogru_2': ('sen-bir-harikasin', 'Sen bir harikasın!'),
    'y_dogru_3': ('bravo', 'Bravo!'),
    'y_dogru_4': ('yapabilecegini-biliyordun', 'Yapabileceğini biliyordun!'),
    'y_tebrikler': ('tebrikler', 'Tebrikler!'),
    'y_caliskan': ('sen-cok-caliskan-bir-ogrencisin', 'Sen çok çalışkan bir öğrencisin.'),
}
ESKI = ['y_dogru_5', 'y_dogru_6', 'y_yasasin', 'y_bitis_tam', 'y_bitis']   # artık kullanılmayan tebrikler


def oku(p):
    r = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', str(p), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'],
                       capture_output=True, check=True).stdout
    return np.frombuffer(r, '<i2').astype(float) / 32768


def yaz(v, hedef, kbps=64):
    v = np.atleast_2d(v.T).T if v.ndim == 1 else v
    with tempfile.TemporaryDirectory() as d:
        w = Path(d) / 'a.wav'
        with wave.open(str(w), 'wb') as f:
            f.setnchannels(v.shape[1]); f.setsampwidth(2); f.setframerate(SR)
            f.writeframes((np.clip(v, -1, 1) * 32767).astype('<i2').tobytes())
        hedef.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(w), '-b:a', f'{kbps}k', str(hedef)], check=True)


def kirp(x):
    w = 441
    db = np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + w] ** 2)) + 1e-9) for i in range(0, len(x) - w, w)])
    on = np.where(db > db.max() - 35)[0]
    a, b = max(0, on[0] * w - int(.06 * SR)), min(len(x), (on[-1] + 1) * w + int(.06 * SR))
    x = x[a:b].copy()
    n1, n2 = int(.01 * SR), int(.05 * SR)
    x[:n1] *= np.linspace(0, 1, n1); x[-n2:] *= np.linspace(1, 0, n2)
    return x


def dengele(x, rms_db=-17.0, tepe_db=-1.0):
    sesli = x[np.abs(x) > np.abs(x).max() * .05]
    k = 10 ** (rms_db / 20) / np.sqrt(np.mean(sesli ** 2))
    k = min(k, 10 ** (tepe_db / 20) / np.abs(x).max())
    return x * k


def hiz(x, kat):   # hız ve perde birlikte değişir (plak gibi)
    n = int(len(x) / kat)
    return np.interp(np.arange(n) * kat, np.arange(len(x)), x)


def kalabalik(x):
    rng = np.random.default_rng(11)
    katlar = [1.0, .80, .86, .92, .97, 1.04, 1.09, 1.14, 1.18, 1.22]
    rng.shuffle(katlar)
    uz = int(SR * (len(x) / SR / .8 + .45))
    out = np.zeros((uz, 2))
    for i, kat in enumerate(katlar):
        y = hiz(x, kat)
        bas = 0 if kat == 1.0 else int(SR * rng.uniform(0, .4))
        kaz = 1.0 if kat == 1.0 else rng.uniform(.45, .85)
        pan = 0 if kat == 1.0 else rng.uniform(-.85, .85)        # sağa-sola yayılım
        sol, sag = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        n = min(len(y), uz - bas)
        out[bas:bas + n, 0] += y[:n] * kaz * sol * 1.414
        out[bas:bas + n, 1] += y[:n] * kaz * sag * 1.414
    son = np.where(np.abs(out).max(axis=1) > 1e-4)[0][-1]
    out = out[:son + 1]
    n = int(.6 * SR); out[-n:] *= np.linspace(1, 0, n)[:, None] ** 1.5         # sonda yavaşça söner
    return out / np.abs(out).max() * 10 ** (-1 / 20)


def main():
    lp = SES / 'liste.json'
    liste = json.loads(lp.read_text(encoding='utf-8'))
    for k, (dosya, metin) in KONUSMA.items():
        x = dengele(kirp(oku(OZ / f'{dosya}.m4a')))
        yaz(x, SES / f'{k}.mp3')
        liste[k] = {'hedef': metin, 'kaynak': "Ceylan Öğretmen'in kaydı", 'okunan': metin, 'gecti': True}
        print(f'{k:12} {len(x) / SR:.2f} sn  {metin}')
    for k in ESKI:
        liste.pop(k, None); (SES / f'{k}.mp3').unlink(missing_ok=True)
    lp.write_text(json.dumps(liste, ensure_ascii=False, indent=1), encoding='utf-8')
    a = kalabalik(kirp(oku(OZ / 'alkis.m4a')))
    yaz(a, KOK / 'kaynak' / 'ses-efekt-alkis' / 'alkis.mp3', 96)
    print(f'kalabalık alkış: {len(a) / SR:.2f} sn, 10 katman')


if __name__ == '__main__':
    main()
