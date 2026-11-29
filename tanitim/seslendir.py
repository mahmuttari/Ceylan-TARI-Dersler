#!/usr/bin/env python3
"""Tanıtım videosunun seslendirmesi: ElevenLabs "Deniz" (oyunlardakiyle aynı ses ve ayar).
Her bölüm ayrı kayıt: ses/<anahtar>.mp3; konuşma tanımayla doğrulanır. Anahtar vekil sunucudan gelir.

    python3 tanitim/seslendir.py
"""
import json, subprocess, sys
from pathlib import Path
KOK = Path(__file__).resolve().parent
sys.path.insert(0, str(KOK.parent / 'hece-balon' / 'araclar'))
import seslendir as S   # Hece Balonları'nın ElevenLabs yardımcıları (istek, uret, dok)

METIN = {
    '0_giris': "Ceylan Öğretmen'in dijital sınıfına hoş geldiniz!",
    '1_anetil': 'Anetil oyununda kelimeyi dinle, resme bak, doğru yazılanı seç.',
    '2_a-harfi': 'A Harfi Avı\'nda tahtadaki A harflerini bul!',
    '3_n-harfi': "N Harfi Akvaryumu'nda oltayı indir, N yazan balıkları yakala.",
    '4_hece': "Sihirbazın Şapkası'ndan çıkan heceleri sınıfça birlikte oku.",
    '5_balon': "Sayıyı Vur'da leyleklerin taşıdığı balonları sırayla vur!",
    '6_hece-balon': 'Hece Balonları\'nda kovboyla heceleri vur, cümleyi tamamla.',
    '7_kapanis': 'Hepsi ücretsiz, kayıt yok. Telefonda, tablette, bilgisayarda. Ceylanöğretmen nokta com!',
}


def sure(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


def main():
    (KOK / 'ses').mkdir(exist_ok=True)
    kayit = {}
    for k, t in METIN.items():
        f = KOK / 'ses' / f'{k}.mp3'
        if not f.exists():
            S.uret(t, f)
        duyulan = S.dok(f)
        kayit[k] = {'metin': t, 'duyulan': duyulan, 'sure': round(sure(f), 2)}
        print(f'{k:14} {kayit[k]["sure"]:5.2f} sn  "{t}" -> "{duyulan}"')
    (KOK / 'ses' / 'liste.json').write_text(json.dumps(kayit, ensure_ascii=False, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
