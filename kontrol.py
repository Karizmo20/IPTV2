# --- Çalışmayan linkin yedeğini bul ---
import re, urllib.parse
from concurrent.futures import ThreadPoolExecutor

def calisiyor(blok, url=None):
    basliklar = {"User-Agent": "Mozilla/5.0"}
    for s in blok:
        if s.startswith("#EXTVLCOPT:http-user-agent="):
            basliklar["User-Agent"] = s.split("=", 1)[1]
        if s.startswith("#EXTVLCOPT:http-referrer="):
            basliklar["Referer"] = s.split("=", 1)[1]
    try:
        istek = urllib.request.Request(url or blok[-1].strip(), headers=basliklar)
        with urllib.request.urlopen(istek, timeout=10) as r:
            veri = r.read(200000).decode("utf-8-sig", "ignore")
            adres = r.geturl()
        if not veri.startswith("#EXTM3U"):
            return False
        alt = [s.strip() for s in veri.splitlines() if s.strip() and not s.startswith("#")]
        if alt and url is None and "#EXT-X-STREAM-INF" in veri:
            return calisiyor(blok, urllib.parse.urljoin(adres, alt[0]))
        return bool(alt)
    except Exception:
        return False

def kimlik_al(baslik):
    return baslik.split('tvg-id="')[1].split('"')[0].split("@")[0] if 'tvg-id="' in baslik else ""

yedekler = {}
for ulke in ("tr", "be", "nl"):
    metin = urllib.request.urlopen(KAYNAK.replace("tr.m3u", ulke + ".m3u"), timeout=30).read().decode("utf-8")
    blok = []
    for satir in metin.splitlines():
        if satir.startswith("#EXTINF"):
            blok = [satir]
        elif blok:
            blok.append(satir)
            if satir and not satir.startswith("#"):
                if not re.match(r"https?://\d+\.\d+\.\d+\.\d+", satir):  # çıplak IP adreslerini alma
                    yedekler.setdefault(kimlik_al(blok[0]), []).append(blok)
                blok = []

try:
    with open("ozel.m3u", encoding="utf-8-sig") as f:
        benim = {s.strip() for s in f if s.startswith("http")}
except FileNotFoundError:
    benim = set()

# Ek yedek kaynaklar: yalnızca aşağıdaki sunuculardaki linkler alınır
EK_KAYNAKLAR = [
    "https://raw.githubusercontent.com/umutderler66/turkiye-iptv-m3u-m3u8/main/kanallar.m3u",
]
GUVENILEN = ("medya.trt.com.tr", "ercdn.net", "daioncdn.net", "dygdigital.com", "mncdn.com", "tgrthaber.com", "tjk.org")

def sade(baslik):
    ad = re.sub(r"\(.*?\)|\[.*?\]", "", baslik.split(",")[-1])
    ad = ad.replace("İ", "i").lower().translate(str.maketrans("çğıöşü", "cgiosu"))
    return re.sub(r"[^a-z0-9]", "", ad)

ek_yedek = {}
for kaynak in EK_KAYNAKLAR:
    try:
        metin = urllib.request.urlopen(kaynak, timeout=30).read().decode("utf-8-sig")
    except Exception:
        print("UYARI: kaynak açılamadı:", kaynak)
        continue
    baslik = ""
    for satir in metin.splitlines():
        if satir.startswith("#EXTINF"):
            baslik = satir
        elif baslik and satir.startswith("http"):
            adres = satir.split("#")[0].strip()
            sunucu = urllib.parse.urlparse(adres).hostname or ""
            if any(sunucu == d or sunucu.endswith("." + d) for d in GUVENILEN):
                ek_yedek.setdefault(sade(baslik), []).append([baslik, adres])
            baslik = ""

def onar(b):
    if b[-1].strip() in benim or calisiyor(b):
        return None
    adaylar = list(yedekler.get(kimlik_al(b[0]), []))
    if kimlik_al(b[0]).endswith(".tr"):
        adaylar += ek_yedek.get(sade(b[0]), [])
    for aday in adaylar:
        if aday[-1] != b[-1] and calisiyor(aday):
            b[1:] = aday[1:]
            return "Yedeğe geçildi"
    return "Çalışan link bulunamadı"

with ThreadPoolExecutor(10) as havuz:
    for b, sonuc in zip(secilen, havuz.map(onar, secilen)):
        if sonuc:
            print(sonuc + ":", b[0].split(",")[-1])

