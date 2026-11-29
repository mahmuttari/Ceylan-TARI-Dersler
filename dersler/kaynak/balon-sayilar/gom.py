#!/usr/bin/env python3
"""n1..n20.mp3 kayıtlarını, öğretmenin 6 tebriğini ve kalabalık alkışı dersler/1i-vur-balon-avi.html içine <audio id="numSoundN" data-src="data:..."> olarak gömer.
Tekrar çalıştırılabilir: önceki sayı etiketlerini silip yenilerini koyar.

    python3 dersler/kaynak/balon-sayilar/gom.py
"""
import base64, re
from pathlib import Path
KOK = Path(__file__).resolve().parent
OYUN = KOK.parents[1] / '1i-vur-balon-avi.html'
s = OYUN.read_text(encoding='utf-8')
s = re.sub(r'<audio id="(numSound\d+|praiseSound\d+|crowdSound)"[^>]*></audio>\n', '', s)
etiket = ''.join(f'<audio id="numSound{i}" preload="none" data-src="data:audio/mpeg;base64,'
                 f'{base64.b64encode((KOK / f"n{i}.mp3").read_bytes()).decode()}"></audio>\n' for i in range(1, 21))
# Bitiş: Ceylan Öğretmen'in tebrikleri (Hece Balonları'yla aynı işlenmiş kayıtlar) ve kalabalık alkış
HB = KOK.parents[2] / 'hece-balon' / 'kaynak'
TEBRIK = ['y_dogru_1', 'y_dogru_2', 'y_dogru_3', 'y_dogru_4', 'y_tebrikler', 'y_caliskan']
etiket += ''.join(f'<audio id="praiseSound{i}" preload="none" data-src="data:audio/mpeg;base64,'
                  f'{base64.b64encode((HB / "ses" / f"{k}.mp3").read_bytes()).decode()}"></audio>\n' for i, k in enumerate(TEBRIK, 1))
etiket += ('<audio id="crowdSound" preload="none" data-src="data:audio/mpeg;base64,'
           + base64.b64encode((HB / 'ses-efekt-alkis' / 'alkis.mp3').read_bytes()).decode() + '"></audio>\n')
m = re.search(r'<audio id="cheerSound"[^>]*></audio>\n', s)
assert m, 'cheerSound etiketi bulunamadı'
s = s[:m.end()] + etiket + s[m.end():]
OYUN.write_text(s, encoding='utf-8')
print(OYUN.name, f'{len(s.encode()) // 1024} KB; 20 sayı gömüldü')
