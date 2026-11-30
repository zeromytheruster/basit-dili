"""Otomatik sürüm kontrolü ve GitHub Releases üzerinden güncelleme."""

import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

from basit import __version__

# GitHub deponu oluşturduktan sonra burayı "kullanici_adi/depo_adi" olarak güncelle:
GITHUB_DEPO = "zeromytheruster/basit-dili"
ONBELLEK_SURESI = 60 * 60  # 1 saat (saniye)


def _surum_demeti(s):
    parcalar = []
    for p in str(s).lstrip("vV").split("."):
        rakam = "".join(c for c in p if c.isdigit())
        parcalar.append(int(rakam) if rakam else 0)
    return tuple(parcalar)


def _onbellek_yolu():
    kok = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    return os.path.join(kok, "Basit", "guncelleme.json")


def _son_surumu_al(zaman_asimi=1.5):
    if not GITHUB_DEPO or GITHUB_DEPO == "XXXX/XXXXX":
        return None
    url = f"https://api.github.com/repos/{GITHUB_DEPO}/releases/latest"
    istek = urllib.request.Request(
        url,
        headers={"Accept": "application/vnd.github+json", "User-Agent": f"Basit/{__version__}"},
    )
    with urllib.request.urlopen(istek, timeout=zaman_asimi) as yanit:
        return json.loads(yanit.read().decode("utf-8"))


def _onbellekten_oku():
    yol = _onbellek_yolu()
    try:
        with open(yol, encoding="utf-8") as f:
            veri = json.load(f)
        if time.time() - veri.get("zaman", 0) < ONBELLEK_SURESI:
            return veri.get("surum")
    except (OSError, ValueError, TypeError):
        pass
    return None


def _onbellege_yaz(surum):
    yol = _onbellek_yolu()
    try:
        os.makedirs(os.path.dirname(yol), exist_ok=True)
        with open(yol, "w", encoding="utf-8") as f:
            json.dump({"zaman": time.time(), "surum": surum}, f)
    except OSError:
        pass


def guncelleme_kontrol():
    """Yeni sürüm varsa kullanıcıya bilgi mesajı yazar. Hata veya çevrimdışında sessiz kalır."""
    if os.environ.get("BASIT_GUNCELLEME_KAPAT") == "1":
        return
    if not GITHUB_DEPO or GITHUB_DEPO == "XXXX/XXXXX":
        return

    yeni_surum = _onbellekten_oku()
    if yeni_surum is None:
        try:
            veri = _son_surumu_al(zaman_asimi=1.5)
            yeni_surum = (veri or {}).get("tag_name", "").lstrip("vV")
            if yeni_surum:
                _onbellege_yaz(yeni_surum)
        except Exception:
            return

    if yeni_surum and _surum_demeti(yeni_surum) > _surum_demeti(__version__):
        print(
            f"Basit'in yeni sürümü mevcut (v{yeni_surum})! "
            f"github.com/{GITHUB_DEPO} linkinden, etkileşimli modda 'guncelle' yazarak "
            f"veya terminalde 'basit --guncelle' ile güncelleyebilirsin!"
        )


def guncelle():
    """En son sürümü GitHub Releases'tan indirir ve mevcut kurulumun üzerine kurar."""
    if not GITHUB_DEPO or GITHUB_DEPO == "XXXX/XXXXX":
        print("Güncelleme için önce basit/guncelle.py içindeki GITHUB_DEPO adresini ayarlayın.")
        return 1

    print("Yeni sürüm denetleniyor...")
    try:
        veri = _son_surumu_al(zaman_asimi=8.0)
    except Exception as e:
        print(f"Güncelleme sunucusuna ulaşılamadı: {e}")
        return 1

    yeni_surum = (veri or {}).get("tag_name", "").lstrip("vV")
    if not yeni_surum:
        print("Yayınlanmış sürüm bilgisi bulunamadı.")
        return 1

    if _surum_demeti(yeni_surum) <= _surum_demeti(__version__):
        print(f"Basit zaten güncel (v{__version__}).")
        return 0

    print(f"Yeni sürüm bulundu: v{yeni_surum} (mevcut: v{__version__})")

    if sys.platform.startswith("win"):
        for varlik in veri.get("assets", []):
            ad = varlik.get("name", "")
            indirme_url = varlik.get("browser_download_url", "")
            if ad.lower().endswith(".exe") and "kurulum" in ad.lower() and indirme_url:
                hedef = os.path.join(tempfile.gettempdir(), f"basit-kurulum-{yeni_surum}.exe")
                print(f"İndiriliyor: {ad}...")
                try:
                    urllib.request.urlretrieve(indirme_url, hedef)
                except Exception as e:
                    print(f"İndirme başarısız: {e}")
                    return 1
                print("Güncelleme başlatılıyor...")
                subprocess.Popen([hedef, "/SILENT", "/CLOSEAPPLICATIONS"])
                return 0

    print(f"Bu sistem için otomatik kurulum bulunamadı. İndirme sayfası: https://github.com/{GITHUB_DEPO}/releases/latest")
    return 0
