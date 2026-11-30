#!/usr/bin/env python3
"""Tanıtım videosunu birleştirir: tanitim/ceylanogretmen-tanitim.mp4 (1920x1080, 30 kare/sn, 60 sn).

Girdi: klipler/giris.mp4, klipler/<oyun>.mp4 (kaydet.mjs), klipler/kapanis.mp4 (kaydet-kart.mjs),
klipler/etiket-<oyun>.png (etiket.mjs), ses/*.mp3 (seslendir.py), muzik/muzik.mp3 (ElevenLabs müzik).
Bölümler 0,4 sn'lik geçişle (xfade) bağlanır; konuşma bölüm başından 0,35 sn sonra girer; müzik konuşmada
kendiliğinden kısılır (sidechain); son ses EBU R128'e göre -16 LUFS'a getirilir (web/sosyal medya düzeyi).

    python3 tanitim/birlestir.py
"""
import subprocess
from pathlib import Path

KOK = Path(__file__).resolve().parent
import json, re, base64
OYUNLAR = ['anetil', 'a-harfi', 'n-harfi', 'balon', 'hece-balon']      # Sihirbazın Şapkası videoda yok
GECIS = 0.4
# Sayıyı Vur daha uzun: önce tanıtım cümlesi, sonra vuruşlar ve oyunun kendi sesi (sayılar)
SURE = {'giris': 5.4, 'kapanis': 10.0, 'balon': 12.0, **{o: 8.75 for o in OYUNLAR if o != 'balon'}}
BASLA = {o: 0.6 for o in OYUNLAR}          # oyun kaydının ilk 0,6 sn'si atlanır
ETIKET_YER = {'hece-balon': (0, -330)}     # Hece Balonları'nda etiket atın üstüne binmesin
SES = ['0_giris', '1_anetil', '2_a-harfi', '3_n-harfi', '5_balon', '6_hece-balon', '7_kapanis']
DEPO = KOK.parent
OYUN_SESI = {'balon': DEPO / 'dersler' / 'kaynak' / 'balon-sayilar'}   # n<sayı>.mp3


def oyun_sesleri():
    """klipler/<oyun>.sesler.json -> [(oyun, sn, dosya)]; kuş cıvıltısı oyun dosyasındaki gömülü kayıttan çıkarılır."""
    kus = KOK / 'klipler' / 'kus.wav'
    if not kus.exists():
        h = (DEPO / 'dersler' / '1i-vur-balon-avi.html').read_text(encoding='utf-8')
        m = re.search(r'id="birdSound"[^>]*data-src="data:audio/wav;base64,([^"]+)"', h)
        kus.write_bytes(base64.b64decode(m.group(1)))
    olay = []
    for o, klasor in OYUN_SESI.items():
        for t, ad in json.loads((KOK / 'klipler' / f'{o}.sesler.json').read_text()):
            t -= BASLA[o]
            if not 0 <= t < SURE[o] - 0.3:
                continue
            f = kus if ad == 'bird' else klasor / f'{ad}.mp3'
            if f.exists():
                olay.append((o, t, f))
    return olay


def main():
    sira = ['giris'] + OYUNLAR + ['kapanis']
    girdi, f = [], []
    for i, ad in enumerate(sira):
        ss = BASLA.get(ad, 0)
        girdi += ['-ss', str(ss), '-t', str(SURE[ad]), '-i', str(KOK / 'klipler' / f'{ad}.mp4')]
    n = len(sira)
    for i, o in enumerate(OYUNLAR):
        girdi += ['-loop', '1', '-t', str(SURE[o]), '-i', str(KOK / 'klipler' / f'etiket-{o}.png')]
    for s in SES:
        girdi += ['-i', str(KOK / 'ses' / f'{s}.mp3')]
    girdi += ['-i', str(KOK / 'muzik' / 'muzik.mp3')]
    olaylar = oyun_sesleri()
    for _, _, dosya in olaylar:
        girdi += ['-i', str(dosya)]

    # görüntü: her bölüm 30 kare/sn, oyunlara etiket (0,5 sn'de belirir, sonda kaybolur)
    for i, ad in enumerate(sira):
        # kayıt kısa kalırsa son kare uzatılır; her bölüm tam SURE saniye olur (yoksa geçiş zinciri erken biter)
        f.append(f'[{i}:v]fps=30,scale=1920:1080,setsar=1,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=3,trim=duration={SURE[ad]},setpts=PTS-STARTPTS,settb=AVTB[v{i}]')
    for j, o in enumerate(OYUNLAR):
        vi, ei = 1 + j, n + j
        d = SURE[o]
        f.append(f'[{ei}:v]format=rgba,fade=t=in:st=0.45:d=0.35:alpha=1,fade=t=out:st={d - 0.75:.2f}:d=0.35:alpha=1[e{j}]')
        x, y = ETIKET_YER.get(o, (0, 0))
        f.append(f'[v{vi}][e{j}]overlay={x}:{y}:shortest=1[w{vi}]')
    akis, bas = 'v0', []
    t = 0.0
    for i in range(n):
        bas.append(t if i == 0 else t)
        ad = sira[i]
        etiket = f'w{i}' if ad in OYUNLAR else f'v{i}'
        if i == 0:
            akis = etiket; t = SURE[ad]; bas[0] = 0.0; continue
        ofs = t - GECIS
        bas[i] = ofs
        f.append(f'[{akis}][{etiket}]xfade=transition=fade:duration={GECIS}:offset={ofs:.3f}[x{i}]')
        akis = f'x{i}'; t = ofs + SURE[ad]
    toplam = t
    # ses: konuşmalar bölüm başına yerleşir
    ai0 = n + len(OYUNLAR)
    karisim = []
    for k, s in enumerate(SES):
        gecik = int((bas[k] + 0.35) * 1000)
        f.append(f'[{ai0 + k}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={gecik}|{gecik}[s{k}]')
        karisim.append(f'[s{k}]')
    oi0 = ai0 + len(SES) + 1
    for k, (o, t, _) in enumerate(olaylar):                 # oyunun kendi sesleri (sayılar, kuş)
        gecik = int((bas[sira.index(o)] + t) * 1000)
        f.append(f'[{oi0 + k}:a]aresample=44100,aformat=channel_layouts=stereo,volume=0.9,adelay={gecik}|{gecik}[g{k}]')
        karisim.append(f'[g{k}]')
    f.append(f'{"".join(karisim)}amix=inputs={len(karisim)}:normalize=0,volume=1.0,apad=whole_dur={toplam:.3f}[konus]')
    f.append('[konus]asplit=2[konus1][yan]')
    mi = ai0 + len(SES)
    f.append(f'[{mi}:a]aresample=44100,aformat=channel_layouts=stereo,atrim=0:{toplam:.3f},volume=0.32,'
             f'afade=t=in:d=0.6,afade=t=out:st={toplam - 2.2:.3f}:d=2.2[muz]')
    f.append('[muz][yan]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=450[muzk]')
    f.append(f'[konus1][muzk]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,atrim=0:{toplam:.3f}[ses]')
    cikis = KOK / 'ceylanogretmen-tanitim.mp4'
    komut = ['ffmpeg', '-y', '-loglevel', 'error', *girdi, '-filter_complex', ';'.join(f), '-map', f'[{akis}]', '-map', '[ses]',
             '-c:v', 'libx264', '-crf', '19', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '160k',
             '-ar', '44100', '-movflags', '+faststart', '-t', f'{toplam:.3f}', str(cikis)]
    subprocess.run(komut, check=True)
    print(f'{cikis.name}: {toplam:.1f} sn; bölüm başları:', ', '.join(f'{a} {b:.1f}' for a, b in zip(sira, bas)))


if __name__ == '__main__':
    main()
