#!/usr/bin/env python3
"""Hece Balonları seslendirmeleri: Evren (evren-llmapi.ssyz.org.tr) voxcpm2 modeli, "nova" sesi.

Her kayıt üretildikten sonra Evren'in konuşma tanıma modeliyle (qwen3-asr) yazıya dökülür ve metinle
karşılaştırılır; tutmazsa başka bir yazımla yeniden denenir. Kayıtlar perdeyi bozmadan %10 yavaşlatılır,
24 kHz tek kanal 40 kb/sn mp3'e çevrilir ve kaynak/ses/<anahtar>.mp3 olarak saklanır. kaynak/ses/liste.json
metni ve sonucu tutar; metni değişmeyen kayıt yeniden üretilmez.

Anahtar dosyaya yazılmaz: bulut ortamında vekil sunucu Authorization başlığını kendisi ekler. Kendi
bilgisayarında EVREN_API_KEY ortam değişkeni tanımlanır.

    python3 araclar/seslendir.py            # eksik ya da metni değişen kayıtları üret
    python3 araclar/seslendir.py --hepsi    # hepsini yeniden üret
    python3 araclar/seslendir.py --gecmeyen # yalnız doğrulamadan geçmeyenleri yeniden dene
"""
import difflib, json, os, re, subprocess, sys, tempfile, time, urllib.request
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
SES = KOK / 'kaynak' / 'ses'
API = 'https://evren-llmapi.ssyz.org.tr/v1'
ANAHTAR = os.environ.get('EVREN_API_KEY', 'proxy-injected')
MODEL, SESI, ASR = 'voxcpm2', 'nova', 'qwen3-asr-1.7b'

ICERIK = json.loads((KOK / 'kaynak' / 'icerik.json').read_text(encoding='utf-8'))
Y = ICERIK['yonergeler']


def metinler():
    """Anahtar -> okunacak yazımlar (ilki asıl metin; tutmazsa sıradaki denenir)."""
    m = {}
    for b in ICERIK['bolumler']:
        for o in b['ogeler']:
            c = o['cumle']
            sade_c = c.replace(',', '')
            m['c_' + o['id']] = list(dict.fromkeys([c, c[:-1] + '!', sade_c, sade_c[:-1] + '!']))
            k = o['eksik']
            m['k_' + o['id']] = [k + '.', k + '!', f'{k}, {k}.', k.capitalize() + '.', k.capitalize() + '!']
    m['y_baslangic'] = [Y['baslangic']]
    m['y_anetil'] = ['Birinci bölüm: Anetil harfleri!']
    m['y_okurim'] = ['İkinci bölüm: Okurım harfleri!']
    m['y_karisik'] = ['Karışık bölüm: iki grup birlikte!']
    for i, t in enumerate(Y['dogru'], 1):
        m[f'y_dogru_{i}'] = [t]
    for i, t in enumerate(Y['yanlis'], 1):
        m[f'y_yanlis_{i}'] = [t]
    m['y_bitis'] = [Y['bitis']]
    return m


def sade(t):
    t = t.replace('I', 'ı').replace('İ', 'i').lower()
    return re.sub(r'[^a-zçğıöşü0-9 ]', ' ', t).split()


def istek(yol, govde, dosya=None):
    if dosya:
        sinir = '----hecebalon' + str(time.time_ns())
        parca = []
        for ad, deger in govde.items():
            parca.append(f'--{sinir}\r\nContent-Disposition: form-data; name="{ad}"\r\n\r\n{deger}\r\n'.encode())
        parca.append(f'--{sinir}\r\nContent-Disposition: form-data; name="file"; filename="ses.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n'.encode())
        parca.append(Path(dosya).read_bytes())
        parca.append(f'\r\n--{sinir}--\r\n'.encode())
        veri, tur = b''.join(parca), f'multipart/form-data; boundary={sinir}'
    else:
        veri, tur = json.dumps(govde).encode(), 'application/json'
    r = urllib.request.Request(API + yol, data=veri, method='POST',
                               headers={'Authorization': 'Bearer ' + ANAHTAR, 'Content-Type': tur})
    for deneme in range(4):
        try:
            with urllib.request.urlopen(r, timeout=180) as y:
                return y.read()
        except Exception:  # ağ hatasında 2, 4, 8 sn bekleyip yeniden dene
            if deneme == 3:
                raise
            time.sleep(2 ** (deneme + 1))


def uret(metin, cikis):
    ham = istek('/audio/speech', {'model': MODEL, 'input': metin, 'voice': SESI})
    with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as t:
        t.write(ham)
    sus = 'silenceremove=start_periods=1:start_threshold=-45dB'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', t.name,
                    '-af', f'atempo=0.9,{sus},areverse,{sus},areverse,apad=pad_dur=0.12',
                    '-ac', '1', '-ar', '24000', '-b:a', '40k', str(cikis)], check=True)
    os.unlink(t.name)


def dok(dosya):
    return json.loads(istek('/audio/transcriptions', {'model': ASR, 'language': 'tr'}, dosya=dosya)).get('text', '')


def benzer(a, b):
    return difflib.SequenceMatcher(None, ' '.join(sade(a)), ' '.join(sade(b))).ratio()


def gecti_mi(k, hedef, duyulan):
    if k.startswith('k_'):  # kelime kaydında kelimenin kendisi duyulmalı
        return sade(hedef)[0] in sade(duyulan)
    return benzer(hedef, duyulan) >= 0.8


def main():
    hepsi = '--hepsi' in sys.argv
    gecmeyen = '--gecmeyen' in sys.argv
    SES.mkdir(parents=True, exist_ok=True)
    liste_yol = SES / 'liste.json'
    liste = json.loads(liste_yol.read_text(encoding='utf-8')) if liste_yol.exists() else {}
    m = metinler()
    for k in list(liste):
        if k not in m:
            liste.pop(k)
            (SES / f'{k}.mp3').unlink(missing_ok=True)
    sorun = []
    for k, yazimlar in m.items():
        hedef = yazimlar[0]
        eski = liste.get(k)
        if not hepsi and eski and eski.get('hedef') == hedef and (SES / f'{k}.mp3').exists() and not (gecmeyen and not eski.get('gecti')):
            if not eski.get('gecti'):
                sorun.append(k)
            continue
        en_iyi = None
        for y in yazimlar:
            dosya = SES / f'{k}.mp3'
            uret(y, dosya)
            duyulan = dok(dosya)
            oran, tamam = benzer(hedef, duyulan), gecti_mi(k, hedef, duyulan)
            print(f'{k:14} {"✓" if tamam else "✗"} {oran:.2f}  "{y}" -> "{duyulan}"', flush=True)
            aday = (tamam, oran, y, duyulan, dosya.read_bytes())
            if en_iyi is None or aday[:2] > en_iyi[:2]:
                en_iyi = aday
            if tamam:
                break
        tamam, oran, y, duyulan, veri = en_iyi
        (SES / f'{k}.mp3').write_bytes(veri)
        liste[k] = {'hedef': hedef, 'okunan': y, 'duyulan': duyulan, 'benzerlik': round(oran, 2), 'gecti': tamam}
        if not tamam:
            sorun.append(k)
        liste_yol.write_text(json.dumps(liste, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'\n{len(m)} kayıt; doğrulamadan geçmeyen: {len(sorun)} {sorun}')


if __name__ == '__main__':
    main()
