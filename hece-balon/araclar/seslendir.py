#!/usr/bin/env python3
"""Hece Balonları seslendirmeleri: ElevenLabs, "Deniz - Warm Turkish Storyteller" sesi (Huhu Yolu ve Balon Avı
ile aynı ses ve ayarlar).

Eksik kayıtları üretir: bütün cümleler (c_*), Huhu Yolu'nda bulunmayan kelimeler (k_*) ve sözlü yönergeler
(y_baslangic, y_anetil, y_okurim, y_karisik); tebrik sözleri üretilmez. Huhu Yolu'ndan alınan kayıtlara (araclar/huhu-sesleri.py)
dokunmaz. Her kayıt ElevenLabs konuşma tanımasıyla (scribe_v1) yazıya dökülüp metinle karşılaştırılır.
Çalışmadan önce kalan krediyi denetler; yetmiyorsa hiçbir şey harcamadan durur.

Anahtar dosyaya yazılmaz: bulut ortamında vekil sunucu xi-api-key başlığını kendisi ekler; kendi
bilgisayarında ELEVENLABS_API_KEY ortam değişkeni tanımlanır.

    python3 araclar/seslendir.py            # eksikleri üret
    python3 araclar/seslendir.py --kuru     # yalnız ne üretileceğini ve kaç karakter tutacağını yaz
"""
import difflib, json, os, re, sys, time, urllib.request, uuid
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
SES = KOK / 'kaynak' / 'ses'
API = 'https://api.elevenlabs.io'
ANAHTAR = os.environ.get('ELEVENLABS_API_KEY', 'proxy-injected')
SES_KIMLIK = '2w5twzryiFg9VNnXphRP'      # Deniz - Warm Turkish Storyteller
MODEL = 'eleven_v4_turbo'
AYAR = {'stability': 0.45, 'similarity_boost': 0.8, 'style': 0.25, 'use_speaker_boost': True, 'speed': 0.92}

ICERIK = json.loads((KOK / 'kaynak' / 'icerik.json').read_text(encoding='utf-8'))


def metinler():
    m = {}
    for b in ICERIK['bolumler']:
        for o in b['ogeler']:
            m['c_' + o['id']] = o['cumle']
            m['k_' + o['id']] = o['eksik']
    y = ICERIK['yonergeler']
    m.update({'y_baslangic': y['baslangic'], 'y_anetil': 'Birinci bölüm: Anetil harfleri!',
              'y_okurim': 'İkinci bölüm: Okurım harfleri!', 'y_karisik': 'Karışık bölüm: iki grup birlikte!'})
    # Tebrik sözleri (y_dogru_*, y_yasasin, y_bitis, y_bitis_tam) burada üretilmez: Ceylan Öğretmen kendi
    # kayıtlarını verir.
    return m


def sade(t):
    return re.sub(r'[^a-zçğıöşü0-9 ]', ' ', t.replace('I', 'ı').replace('İ', 'i').lower()).split()


def istek(yol, govde=None, form=None, dosya=None):
    basliklar = {'xi-api-key': ANAHTAR}
    if form is not None:
        sinir = uuid.uuid4().hex
        parca = [f'--{sinir}\r\nContent-Disposition: form-data; name="{a}"\r\n\r\n{d}\r\n'.encode() for a, d in form.items()]
        parca.append(f'--{sinir}\r\nContent-Disposition: form-data; name="file"; filename="s.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n'.encode())
        parca += [Path(dosya).read_bytes(), f'\r\n--{sinir}--\r\n'.encode()]
        veri = b''.join(parca); basliklar['Content-Type'] = f'multipart/form-data; boundary={sinir}'
    elif govde is not None:
        veri = json.dumps(govde).encode(); basliklar['Content-Type'] = 'application/json'
    else:
        veri = None
    r = urllib.request.Request(API + yol, data=veri, headers=basliklar, method='POST' if veri else 'GET')
    for deneme in range(4):
        try:
            with urllib.request.urlopen(r, timeout=120) as y:
                return y.read()
        except urllib.error.HTTPError as e:
            if e.code in (401, 402, 403, 422) or deneme == 3:
                raise SystemExit(f'ElevenLabs {e.code}: {e.read()[:300]!r}')
        except Exception:
            if deneme == 3:
                raise
        time.sleep(2 ** (deneme + 1))


def uret(metin, cikis):
    govde = {'text': metin, 'model_id': MODEL, 'language_code': 'tr', 'voice_settings': AYAR}
    if len(metin) <= 12:   # kısa metinde model dil şaşırmasın: önceki cümle yalnız bağlam verir, okunmaz
        govde['previous_text'] = 'Şimdi birlikte okuyalım:'
    cikis.write_bytes(istek(f'/v1/text-to-speech/{SES_KIMLIK}?output_format=mp3_44100_64', govde))


def dok(dosya):
    return json.loads(istek('/v1/speech-to-text', form={'model_id': 'scribe_v1', 'language_code': 'tr'}, dosya=dosya)).get('text', '')


def main():
    kuru = '--kuru' in sys.argv
    liste_yol = SES / 'liste.json'
    liste = json.loads(liste_yol.read_text(encoding='utf-8')) if liste_yol.exists() else {}
    m = metinler()
    gerekli = {k: t for k, t in m.items()
               if not (liste.get(k, {}).get('gecti') and liste[k].get('hedef') == t and (SES / f'{k}.mp3').exists())}
    karakter = sum(len(t) for t in gerekli.values())
    print(f'Üretilecek {len(gerekli)} kayıt, yaklaşık {karakter} karakter:', ', '.join(gerekli))
    if kuru or not gerekli:
        return
    a = json.loads(istek('/v1/user/subscription'))
    kalan = a.get('character_limit', 0) - a.get('character_count', 0)
    if kalan < karakter * 1.3:
        sys.exit(f'Kredi yetmiyor: kalan {kalan}, gereken ~{karakter}. Hiçbir şey üretilmedi.')
    sorun = []
    for k, t in gerekli.items():
        dosya = SES / f'{k}.mp3'
        uret(t, dosya)
        duyulan = dok(dosya)
        oran = difflib.SequenceMatcher(None, ' '.join(sade(t)), ' '.join(sade(duyulan))).ratio()
        gecti = (sade(t)[0] in sade(duyulan)) if k.startswith('k_') else oran >= 0.8
        liste[k] = {'hedef': t, 'kaynak': 'ElevenLabs (Deniz)', 'okunan': t, 'duyulan': duyulan, 'benzerlik': round(oran, 2), 'gecti': gecti}
        print(f'{k:14} {"✓" if gecti else "✗"} {oran:.2f}  "{t}" -> "{duyulan}"', flush=True)
        if not gecti:
            sorun.append(k)
        liste_yol.write_text(json.dumps(liste, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'Bitti; doğrulamadan geçmeyen: {sorun}')


if __name__ == '__main__':
    main()
