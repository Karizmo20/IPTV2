import urllib.request

KAYNAK = "https://raw.githubusercontent.com/iptv-org/iptv/master/streams/tr.m3u"

# Listede görmek istediğin kanallar (sıra korunur). Ekleyip çıkarabilirsin.
KANALLAR = """TRT1 ATV KanalD ShowTV StarTV NOW TV8 Kanal7 BeyazTV 360 TRT2
TRTHaber NTV CNNTurk HaberturkTV AHaber HalkTV SozcuTV TGRTHaber 24TV HaberGlobal
TRTSpor ASpor HTSporTV TRTBelgesel DMAX TRTCocuk MinikaCocuk TRTMuzik TRTWorld DiyanetTV CartoonNetwork DisneyJr CiftciTV""".split()

metin = urllib.request.urlopen(KAYNAK, timeout=30).read().decode("utf-8")
bulunan, blok = {}, []
for satir in metin.splitlines():
    if satir.startswith("#EXTINF"):
        blok = [satir]
    elif blok:
        blok.append(satir)
        if satir and not satir.startswith("#"):
            kimlik = blok[0].split('tvg-id="')[1].split(".")[0]
            bulunan.setdefault(kimlik, blok)  # her kanaldan ilk yayın
            blok = []

secilen = [bulunan[k] for k in KANALLAR if k in bulunan]
if not secilen:
    raise SystemExit("Hiç kanal bulunamadı, liste güncellenmedi.")
with open("turk.m3u", "w", encoding="utf-8") as f:
    f.write("#EXTM3U\n" + "".join("\n".join(b) + "\n" for b in secilen))
print(len(secilen), "kanal yazıldı. Eksik:", [k for k in KANALLAR if k not in bulunan])
