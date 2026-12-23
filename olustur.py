import urllib.request

KAYNAK = "https://raw.githubusercontent.com/iptv-org/iptv/master/streams/tr.m3u"

# Listede görmek istediğin kanallar (sıra korunur). Ekleyip çıkarabilirsin.
KANALLAR = """TRT1 ATV KanalD ShowTV StarTV NOW TV8 Kanal7 BeyazTV 360 TRT2
TRTHaber NTV CNNTurk HaberturkTV AHaber HalkTV SozcuTV TGRTHaber 24TV HaberGlobal
TRTSpor ASpor HTSporTV TRTBelgesel DMAX TRTCocuk MinikaCocuk TRTMuzik TRTWorld DiyanetTV CartoonNetwork DisneyJr CiftciTV""".split()

def oku(metin):
    sonuc, blok = {}, []
    for satir in metin.splitlines():
        if satir.startswith("#EXTINF"):
            blok = [satir]
        elif blok:
            blok.append(satir)
            if satir and not satir.startswith("#"):
                kimlik = blok[0].split('tvg-id="')[1].split('"')[0].split(".")[0]
                sonuc.setdefault(kimlik, blok)
                blok = []
    return sonuc

bulunan = oku(urllib.request.urlopen(KAYNAK, timeout=30).read().decode("utf-8"))

try:
    with open("ozel.m3u", encoding="utf-8-sig") as f:
        bulunan.update(oku(f.read()))  # senin linklerin öncelikli
except FileNotFoundError:
    pass

ekstra = [k for k in bulunan if k not in KANALLAR and k not in oku(urllib.request.urlopen(KAYNAK, timeout=30).read().decode("utf-8"))]
secilen = [bulunan[k] for k in KANALLAR + ekstra if k in bulunan]
# --- Logolar ---
import csv, io
LOGO_KAYNAK = "https://raw.githubusercontent.com/iptv-org/database/master/data/logos.csv"
veri = urllib.request.urlopen(LOGO_KAYNAK, timeout=30).read().decode("utf-8")
logolar = {}
for r in csv.DictReader(io.StringIO(veri)):
    ad, _, ulke = r["channel"].partition(".")
    if ulke == "tr" and r["format"] != "SVG":
        logolar.setdefault(ad, r["url"])
for b in secilen:
    ad = b[0].split('tvg-id="')[1].split('"')[0].split(".")[0]
    if ad in logolar and "tvg-logo=" not in b[0]:
        b[0] = b[0].replace("tvg-id=", f'tvg-logo="{logolar[ad]}" tvg-id=', 1)
if not secilen:
    raise SystemExit("Hiç kanal bulunamadı, liste güncellenmedi.")
with open("turk.m3u", "w", encoding="utf-8") as f:
    f.write("#EXTM3U\n" + "".join("\n".join(b) + "\n" for b in secilen))
print(len(secilen), "kanal yazıldı. Eksik:", [k for k in KANALLAR if k not in bulunan])
