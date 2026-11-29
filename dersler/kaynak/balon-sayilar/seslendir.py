#!/usr/bin/env python3
"""Sayıyı Vur (1i-vur-balon-avi.html): 1-20 sayılarının seslendirmesi, ElevenLabs "Deniz" (oyundaki açılış sesiyle aynı).
n<sayı>.mp3 üretir, konuşma tanımayla doğrular; gom.py bunları oyuna gömer.

    python3 dersler/kaynak/balon-sayilar/seslendir.py
"""
import json, sys
from pathlib import Path
KOK = Path(__file__).resolve().parent
sys.path.insert(0, str(KOK.parents[2] / 'hece-balon' / 'araclar'))
import seslendir as S

SAYI = ['bir', 'iki', 'üç', 'dört', 'beş', 'altı', 'yedi', 'sekiz', 'dokuz', 'on', 'on bir', 'on iki', 'on üç',
        'on dört', 'on beş', 'on altı', 'on yedi', 'on sekiz', 'on dokuz', 'yirmi']


def main():
    liste = {}
    for i, s in enumerate(SAYI, 1):
        f = KOK / f'n{i}.mp3'
        metin = ('İ' if s[0] == 'i' else s[0].upper()) + s[1:] + '!'
        if not f.exists():
            S.uret(metin, f)
        # Not: n1 'Bir!' kısa olduğu için ayrıca 'Sayıları sayalım: sıfır,' / 'İki! Üç!' bağlamıyla üretildi
        # (yalnız bağlam; okunmaz). Öteki bağlamda konuşma tanıma '10' duyuyordu.
        duy = S.dok(f)
        sade = ' '.join(S.sade(duy))
        gecti = sade in (s, str(i), s.replace(' ', '')) or str(i) in sade.split() or s in sade
        liste[f'n{i}'] = {'metin': metin, 'duyulan': duy, 'gecti': gecti}
        print(f'n{i:<3} {"✓" if gecti else "✗"} "{metin}" -> "{duy}"')
    (KOK / 'liste.json').write_text(json.dumps(liste, ensure_ascii=False, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
