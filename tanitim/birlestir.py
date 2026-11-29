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
OYUNLAR = ['anetil', 'a-harfi', 'n-harfi', 'hece', 'balon', 'hece-balon']
GECIS = 0.4
SURE = {'giris': 5.4, 'kapanis': 10.0, **{o: 7.9 for o in OYUNLAR}}
BASLA = {o: 0.6 for o in OYUNLAR}          # oyun kaydının ilk 0,6 sn'si atlanır
ETIKET_YER = {}                             # gerekirse oyun başına etiket konumu (x,y kaydırma)
SES = ['0_giris'] + [f'{i + 1}_{o}' for i, o in enumerate(OYUNLAR)] + ['7_kapanis']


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

    # görüntü: her bölüm 30 kare/sn, oyunlara etiket (0,5 sn'de belirir, sonda kaybolur)
    for i, ad in enumerate(sira):
        f.append(f'[{i}:v]fps=30,scale=1920:1080,setsar=1,settb=AVTB,setpts=PTS-STARTPTS[v{i}]')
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
    f.append(f'{"".join(karisim)}amix=inputs={len(SES)}:normalize=0,volume=1.0,apad=whole_dur={toplam:.3f}[konus]')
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
