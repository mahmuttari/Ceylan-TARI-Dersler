#!/usr/bin/env python3
"""ceylanogretmen.com: oyun dosyaları, oyun tanıtım sayfaları, site haritası ve robots.txt.

- oyunlar/<id>.html: her oyun ayrı dosya (ana sayfa onu iframe'e yalnız tıklanınca yükler). Kaynağı depoda
  olanlar oradan kopyalanır (oyunlar.json -> kaynak); her dosyaya noindex ve tanıtım sayfasına kanonik bağ eklenir.
- oyun/<slug>/index.html: Google'ın dizine alacağı tanıtım sayfası (ne öğretir, nasıl oynanır, Oyna düğmesi).
- sitemap.xml, robots.txt.

    python3 araclar/site-derle.py
"""
import html, json, re, shutil
from datetime import date
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
V = json.loads((KOK / 'oyunlar.json').read_text(encoding='utf-8'))
SITE = V['site']
BUGUN = date.today().isoformat()
e = html.escape


def oyun_dosyasi(o):
    hedef = KOK / 'oyunlar' / f"{o['id']}.html"
    if o.get('kaynak'):
        shutil.copyfile((KOK / o['kaynak']).resolve(), hedef)
    s = hedef.read_text(encoding='utf-8')
    s = re.sub(r'\n?<meta name="robots" content="noindex">\n?<link rel="canonical"[^>]*>', '', s, count=1)
    ek = f'\n<meta name="robots" content="noindex">\n<link rel="canonical" href="{SITE}/oyun/{o["slug"]}/">'
    s = re.sub(r'(<head[^>]*>)', lambda m: m.group(1) + ek, s, count=1, flags=re.I)
    hedef.write_text(s, encoding='utf-8')
    return hedef.stat().st_size


SAYFA = '''<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{baslik} | Ceylan Öğretmen – 1. Sınıf Eğitici Oyun</title>
<meta name="description" content="{aciklama}">
<link rel="canonical" href="{adres}">
<link rel="icon" href="/simge/ogretmen.ico" sizes="any">
<link rel="icon" href="/simge/ogretmen-192.png" type="image/png">
<link rel="apple-touch-icon" href="/simge/ogretmen-180.png">
<meta name="theme-color" content="#e0f2fe">
<meta property="og:type" content="website">
<meta property="og:locale" content="tr_TR">
<meta property="og:site_name" content="Ceylan Öğretmen">
<meta property="og:title" content="{baslik}">
<meta property="og:description" content="{aciklama}">
<meta property="og:url" content="{adres}">
<meta property="og:image" content="{gorsel}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{jsonld}</script>
<style>
:root{{color-scheme:light;--ink:#1e293b;--muted:#475569;--brand:#4f46e5}}
*{{box-sizing:border-box}}
body{{margin:0;font-family:'Nunito','Segoe UI',Arial,sans-serif;color:var(--ink);background:linear-gradient(135deg,#e0f2fe 0%,#eef2ff 50%,#fef3c7 100%) fixed;line-height:1.55}}
.kap{{max-width:860px;margin:0 auto;padding:18px 16px 40px}}
nav{{font-size:15px;margin-bottom:14px}} nav a{{color:var(--brand);text-decoration:none;font-weight:700}}
.kart{{background:#fff;border-radius:24px;box-shadow:0 10px 30px #4f46e51f;padding:clamp(18px,4vw,32px)}}
h1{{margin:.1em 0 .3em;font-size:clamp(26px,5vw,40px);line-height:1.15}}
.etiket{{display:inline-block;background:#eef2ff;color:var(--brand);font-weight:800;font-size:13px;padding:4px 12px;border-radius:999px;letter-spacing:.04em;text-transform:uppercase}}
.giris{{font-size:clamp(17px,2.4vw,20px);color:var(--muted)}}
img.ekran{{width:100%;height:auto;border-radius:18px;margin:14px 0;box-shadow:0 6px 20px #0001;aspect-ratio:1200/630;object-fit:cover;background:#e0f2fe}}
.oyna{{display:inline-block;margin:8px 0 4px;padding:14px 34px;border-radius:18px;background:var(--brand);color:#fff;font-size:22px;font-weight:800;text-decoration:none;box-shadow:0 6px 0 #3730a3}}
.oyna:active{{transform:translateY(4px);box-shadow:0 2px 0 #3730a3}}
.kapali{{display:none;margin-top:10px;padding:12px 16px;border-radius:14px;background:#fff7ed;color:#9a3412;font-weight:700}}
h2{{font-size:21px;margin:1.3em 0 .3em}} ul,ol{{padding-left:1.3em}} li{{margin:.25em 0}}
.diger{{display:flex;flex-wrap:wrap;gap:8px;padding:0;list-style:none}}
.diger a{{display:inline-block;padding:8px 14px;border-radius:14px;background:#fff;color:var(--ink);text-decoration:none;font-weight:700;box-shadow:0 3px 10px #0001}}
footer{{margin-top:24px;font-size:14px;color:var(--muted);text-align:center}}
</style>
</head>
<body>
<div class="kap">
  <nav><a href="/">🏠 ceylanogretmen.com</a> › Oyunlar › {baslik}</nav>
  <article class="kart">
    <span class="etiket">{etiket} • 1. Sınıf</span>
    <h1>{emoji} {baslik}</h1>
    <p class="giris">{giris}</p>
    {resim}
    <a class="oyna" id="oyna" href="/#{id}">▶ Oyna</a>
    <div class="kapali" id="kapali">Bu oyun şu anda öğretmenimiz tarafından kapatıldı. Öteki oyunlara göz atabilirsin. 🌸</div>
    <h2>Ne öğretir?</h2>
    <ul>{ogretir}</ul>
    <h2>Nasıl oynanır?</h2>
    <ol>{nasil}</ol>
    <p>Oyun ücretsizdir, kayıt gerektirmez; telefon, tablet ve bilgisayarda tarayıcıda çalışır. Türkiye Yüzyılı Maarif Modeli
    ilk okuma-yazma sırasına göre hazırlanmıştır.</p>
    <h2>Öteki oyunlar</h2>
    <ul class="diger">{diger}</ul>
  </article>
  <footer><img src="/gorsel/ogretmen-yuz.webp" width="22" height="22" alt="" style="vertical-align:-5px;border-radius:7px"> Ceylan Öğretmen'in Dijital Sınıfı • <a href="/">ceylanogretmen.com</a></footer>
</div>
<script>
fetch('/api/ayarlar',{{cache:'no-store'}}).then(function(r){{return r.ok?r.json():null;}}).then(function(a){{
  if(a&&a.oyunlar&&a.oyunlar['{id}']===false){{document.getElementById('oyna').style.display='none';document.getElementById('kapali').style.display='block';}}
}}).catch(function(){{}});
</script>
</body>
</html>
'''


def tanitim(o):
    adres = f"{SITE}/oyun/{o['slug']}/"
    gorsel_yol = KOK / 'gorsel' / f"og-{o['id']}.jpg"
    gorsel = f"{SITE}/gorsel/og-{o['id']}.jpg" if gorsel_yol.exists() else f"{SITE}/gorsel/og-site.jpg"
    resim = (f'<img class="ekran" src="/gorsel/og-{o["id"]}.jpg" width="1200" height="630" alt="{e(o["baslik"])} oyunundan bir görüntü">'
             if gorsel_yol.exists() else '')
    jsonld = json.dumps([
        {'@context': 'https://schema.org', '@type': 'LearningResource', 'name': o['baslik'], 'description': o['aciklama'],
         'url': adres, 'image': gorsel, 'inLanguage': 'tr', 'isAccessibleForFree': True,
         'learningResourceType': 'Eğitici oyun', 'educationalLevel': 'İlkokul 1. sınıf',
         'teaches': o['ogretir'], 'audience': {'@type': 'EducationalAudience', 'educationalRole': 'student'},
         'author': {'@type': 'Person', 'name': 'Ceylan Tarı', 'jobTitle': 'Sınıf Öğretmeni'}},
        {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Ceylan Öğretmen', 'item': SITE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': o['baslik'], 'item': adres}]},
    ], ensure_ascii=False).replace('</', '<\\/')
    diger = ''.join(f'<li><a href="/oyun/{d["slug"]}/">{d["emoji"]} {e(d["baslik"])}</a></li>' for d in V['oyunlar'] if d is not o)
    s = SAYFA.format(baslik=e(o['baslik']), aciklama=e(o['aciklama']), adres=adres, gorsel=gorsel, jsonld=jsonld,
                     etiket=e(o['etiket']), emoji=o['emoji'], giris=e(o['giris']), resim=resim, id=o['id'],
                     ogretir=''.join(f'<li>{e(x)}</li>' for x in o['ogretir']),
                     nasil=''.join(f'<li>{e(x)}</li>' for x in o['nasil']), diger=diger)
    yol = KOK / 'oyun' / o['slug'] / 'index.html'
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(s, encoding='utf-8')


def main():
    for o in V['oyunlar']:
        boy = oyun_dosyasi(o)
        tanitim(o)
        print(f"{o['id']:11} oyunlar/{o['id']}.html {boy // 1024} KB  ->  /oyun/{o['slug']}/")
    adresler = [SITE + '/'] + [f"{SITE}/oyun/{o['slug']}/" for o in V['oyunlar']] + [f'{SITE}/foyler/']
    (KOK / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + ''.join(f'  <url><loc>{a}</loc><lastmod>{BUGUN}</lastmod></url>\n' for a in adresler) + '</urlset>\n', encoding='utf-8')
    (KOK / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nDisallow: /yonetim/\nDisallow: /api/\n\nSitemap: {SITE}/sitemap.xml\n', encoding='utf-8')
    gomulu = (KOK / 'index.html').read_text(encoding='utf-8').count('type="text/plain" id="src-')
    print(f'sitemap.xml: {len(adresler)} adres; robots.txt yazıldı; ana sayfada gömülü oyun: {gomulu}')


if __name__ == '__main__':
    main()
