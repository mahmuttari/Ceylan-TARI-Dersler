import json,re,sys,unicodedata
d=json.load(open(sys.argv[1],encoding="utf-8"))
def kucuk(s): return s.replace("I","ı").replace("İ","i").lower()
UNLU=set("aeıioöuü"); G2=set("okurım"); NOK=set(".,!? ")
def hecele(w):
    w=list(w); vi=[i for i,c in enumerate(w) if c in UNLU]; out=[]; bas=0
    for a,b in zip(vi,vi[1:]):
        kes=b-1 if b-a>1 else b   # sonraki ünlüden önceki tek ünsüz sonraki heceye
        out.append("".join(w[bas:kes])); bas=kes
    out.append("".join(w[bas:])); return out
BICIM=re.compile(r"^[^aeıiou]?[aeıiou][^aeıiou]{0,2}$")
hata=[]; n=0
for b in d["bolumler"]:
    izin=set(b["harfler"]); og=b["ogeler"]
    if len(og)!=12: hata.append(f"{b['id']}: öge sayısı {len(og)}")
    if [x["zorluk"] for x in og]!=sorted(x["zorluk"] for x in og): hata.append(f"{b['id']}: zorluk sırası bozuk")
    if sum(len(x["heceler"])==3 for x in og)<3: hata.append(f"{b['id']}: 3 heceli <3")
    if len({x["eksik"] for x in og})!=12: hata.append(f"{b['id']}: yinelenen eksik kelime")
    for x in og:
        n+=1; i=x["id"]; c=x["cumle"]; e=x["eksik"]; h=x["heceler"]; cl=x["celdirici"]
        if c!=unicodedata.normalize("NFC",c): hata.append(f"{i}: NFC değil")
        kot=set(kucuk(c))-NOK-izin
        if kot: hata.append(f"{i}: (a) cümlede izinsiz harf {kot}")
        for s in h+cl:
            if set(kucuk(s))-izin: hata.append(f"{i}: (a) hecede izinsiz harf {s}")
        if "".join(h)!=e: hata.append(f"{i}: (b) heceler!=eksik")
        ks=re.findall(r"[^\s.,!?]+",c)
        if not 2<=len(ks)<=4: hata.append(f"{i}: kelime sayısı {len(ks)}")
        if ks.count(e)!=1: hata.append(f"{i}: (c) eksik kelime tam kelime olarak 1 kez geçmiyor")
        elif ks.index(e)==0: hata.append(f"{i}: (c) eksik kelime ilk kelime")
        if e!=kucuk(e): hata.append(f"{i}: eksik kelime büyük harfli (özel ad?)")
        if set(h)&set(cl): hata.append(f"{i}: (d) çeldirici=doğru hece {set(h)&set(cl)}")
        if not 4<=len(cl)<=6 or len(set(cl))!=len(cl): hata.append(f"{i}: çeldirici sayısı/yineleme")
        for s in cl:
            if not BICIM.match(s): hata.append(f"{i}: çeldirici hece biçimi geçersiz {s}")
        if len(set(h))!=len(h): hata.append(f"{i}: yinelenen doğru hece")
        if b["id"]=="okurim":
            if not set(kucuk(c))&G2: hata.append(f"{i}: cümlede 2. grup harfi yok")
            if not set(e)&G2: hata.append(f"{i}: (e) eksik kelimede 2. grup harfi yok")
        if hecele(e)!=h: hata.append(f"{i}: (f) otomatik heceleme {hecele(e)} != {h}")
        z=x["zorluk"]
        if z not in (1,2,3) or (z==3)!=(len(h)==3): hata.append(f"{i}: zorluk/hece sayısı uyumsuz")
        print(f"{i}  z{z}  {c:28} {e:8} {'-'.join(h):10} | {' '.join(cl)}")
y=d["yonergeler"]
for k,t,m in [("baslangic",str,0),("bolum1",str,0),("bolum2",str,0),("dogru",list,4),("yanlis",list,2),("kelime_tamam",list,2),("bitis",str,0)]:
    if not isinstance(y.get(k),t) or (m and len(y[k])!=m): hata.append(f"yonergeler.{k} eksik/yanlış")
assert hecele("tatil")==["ta","til"] and hecele("anne")==["an","ne"] and hecele("aile")==["a","i","le"] and hecele("makarna")==["ma","kar","na"]
print(f"\n{n} öge denetlendi; hata: {len(hata)}"); [print(" -",h) for h in hata]
print("SONUÇ:", "TEMİZ" if not hata else "HATALI"); sys.exit(1 if hata else 0)
