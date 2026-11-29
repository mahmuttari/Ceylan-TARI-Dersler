#!/usr/bin/env python3
"""n1..n20.mp3 kayıtlarını dersler/1i-vur-balon-avi.html içine <audio id="numSoundN" data-src="data:..."> olarak gömer.
Tekrar çalıştırılabilir: önceki sayı etiketlerini silip yenilerini koyar.

    python3 dersler/kaynak/balon-sayilar/gom.py
"""
import base64, re
from pathlib import Path
KOK = Path(__file__).resolve().parent
OYUN = KOK.parents[1] / '1i-vur-balon-avi.html'
s = OYUN.read_text(encoding='utf-8')
s = re.sub(r'<audio id="numSound\d+"[^>]*></audio>\n', '', s)
etiket = ''.join(f'<audio id="numSound{i}" preload="none" data-src="data:audio/mpeg;base64,'
                 f'{base64.b64encode((KOK / f"n{i}.mp3").read_bytes()).decode()}"></audio>\n' for i in range(1, 21))
m = re.search(r'<audio id="cheerSound"[^>]*></audio>\n', s)
assert m, 'cheerSound etiketi bulunamadı'
s = s[:m.end()] + etiket + s[m.end():]
OYUN.write_text(s, encoding='utf-8')
print(OYUN.name, f'{len(s.encode()) // 1024} KB; 20 sayı gömüldü')
