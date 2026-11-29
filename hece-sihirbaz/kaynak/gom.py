#!/usr/bin/env python3
"""Sihirbaz görsellerini hece-sihirbaz/index.html içine gömer.

Kaynaklar (bu klasörde, Codex ile üretilip kırpılmış, saydam WebP):
  sihirbaz-govde.webp  sihirbaz + masa (sol eli havada, boş)
  sihirbaz-sapka.webp  masadaki sihir şapkası (ağzı yukarıda)
  sihirbaz-asa.webp    süzülen sihirli asa (dikey, ucu yukarıda)

Betik görselleri küçültür (WebP q86), base64 ile <svg id="clown"> içine
<image> olarak yerleştirir ve JS'teki hatPos / handPos sabitlerini günceller.
SVG koordinat sistemi (viewBox 0 -80 360 520) aynen kalır; svgPt() değişmez.

Kullanım:  python3 hece-sihirbaz/kaynak/gom.py
"""
import base64
import io
import re
from pathlib import Path

from PIL import Image

KAYNAK = Path(__file__).resolve().parent
HTML = KAYNAK.parent / "index.html"

VB_X, VB_Y, VB_W, VB_H = 0, -80, 360, 520

# --- yerleşim (viewBox birimleri) ---------------------------------------
# Gövde: yüksekliği viewBox'a sığar, yatayda ortalanır.
# Şapka: masanın üstünde, ortanın biraz solunda (sağ el masada durur).
SAPKA_GENISLIK = 126
SAPKA_ORTA_X = 172
SAPKA_ALT_Y = 291
SAPKA_AGIZ = (511, 181)        # şapka görselinde ağzın merkezi (kırpılmış piksel)
# Asa: şapkanın sağında süzülür, ucu şapkaya döner.
ASA_MERKEZ = (290, 168)
ASA_BOY = 120
ASA_ACI = -80                  # derece (0 = ucu yukarıda)
# Gövde görselindeki noktalar (kırpılmış piksel):
EL = (160, 318)                # havadaki elin parmak uçları; kart buraya oturur (yüzü kapatmaz)
GOZLER = [(440, 405, 42, 44), (592, 402, 40, 42)]   # x, y, rx, ry
TEN = "#fdb580"                # göz kapağı rengi
CIZGI = "#4a1f0f"              # dış çizgi rengi

GOMME_BOY = {"govde": 700, "sapka": 360, "asa": 420}   # en uzun kenar (px)


def yukle(ad):
    return Image.open(KAYNAK / f"sihirbaz-{ad}.webp").convert("RGBA")


def gom(im, en_uzun):
    w, h = im.size
    k = en_uzun / max(w, h)
    if k < 1:
        im = im.resize((round(w * k), round(h * k)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=86, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def f(x):
    return f"{x:.1f}".rstrip("0").rstrip(".")


def main():
    govde, sapka, asa = yukle("govde"), yukle("sapka"), yukle("asa")

    gw, gh = govde.size
    s = VB_H / gh
    g_w = gw * s
    g_x = VB_X + (VB_W - g_w) / 2
    g_y = VB_Y

    def gp(px, py):
        return g_x + px * s, g_y + py * s

    sw, sh = sapka.size
    h_w = SAPKA_GENISLIK
    h_h = sh * h_w / sw
    h_x = SAPKA_ORTA_X - h_w / 2
    h_y = SAPKA_ALT_Y - h_h
    agiz = (h_x + SAPKA_AGIZ[0] / sw * h_w, h_y + SAPKA_AGIZ[1] / sh * h_h)

    aw, ah = asa.size
    a_h = ASA_BOY
    a_w = aw * a_h / ah

    el = gp(*EL)

    kapaklar = []
    for (ex, ey, rx, ry) in GOZLER:
        cx, cy = gp(ex, ey)
        rxs, rys = rx * s, ry * s
        kapaklar.append(
            f'<g class="blink"><ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rxs)}" ry="{f(rys)}" fill="{TEN}"/>'
            f'<path d="M{f(cx - rxs * .8)} {f(cy + rys * .35)} Q{f(cx)} {f(cy + rys * .9)} {f(cx + rxs * .8)} {f(cy + rys * .35)}" '
            f'stroke="{CIZGI}" stroke-width="2.2" fill="none" stroke-linecap="round"/></g>'
        )

    svg = (
        f'<svg id="clown" viewBox="{VB_X} {VB_Y} {VB_W} {VB_H}" xmlns="http://www.w3.org/2000/svg">\n'
        f'        <!-- Codex ile çizilmiş sihirbaz; kaynak/gom.py üretir, elle düzenleme -->\n'
        f'        <image href="{gom(govde, GOMME_BOY["govde"])}" x="{f(g_x)}" y="{f(g_y)}" width="{f(g_w)}" height="{f(VB_H)}"/>\n'
        f'        <!-- göz kırpma: göz kapakları -->\n'
        f'        {"".join(kapaklar)}\n'
        f'        <!-- süzülen sihirli asa -->\n'
        f'        <g id="wand" transform="translate({f(ASA_MERKEZ[0])} {f(ASA_MERKEZ[1])}) rotate({ASA_ACI})"><g class="wandFloat"><g class="wandWave">'
        f'<image href="{gom(asa, GOMME_BOY["asa"])}" x="{f(-a_w / 2)}" y="{f(-a_h / 2)}" width="{f(a_w)}" height="{f(a_h)}"/></g></g></g>\n'
        f'        <!-- sihir şapkası (masada, ağzı açık) -->\n'
        f'        <g id="hat"><image href="{gom(sapka, GOMME_BOY["sapka"])}" x="{f(h_x)}" y="{f(h_y)}" width="{f(h_w)}" height="{f(h_h)}"/></g>\n'
        f'      </svg>'
    )

    html = HTML.read_text(encoding="utf-8")
    html, n = re.subn(r'<svg id="clown".*?</svg>', lambda m: svg, html, count=1, flags=re.S)
    assert n == 1, "svg#clown bulunamadı"
    html, n1 = re.subn(r"const hatPos  = \(\) => svgPt\([^)]*\);",
                       f"const hatPos  = () => svgPt({f(agiz[0])}, {f(agiz[1])});", html)
    html, n2 = re.subn(r"const handPos = \(\) => svgPt\([^)]*\);",
                       f"const handPos = () => svgPt({f(el[0])}, {f(el[1])});", html)
    assert n1 == 1 and n2 == 1, "hatPos/handPos satırları bulunamadı"
    HTML.write_text(html, encoding="utf-8")
    print(f"gömüldü: {HTML} ({len(html.encode()) // 1024} KB)")
    print(f"  hatPos=({f(agiz[0])}, {f(agiz[1])})  handPos=({f(el[0])}, {f(el[1])})")


if __name__ == "__main__":
    main()
