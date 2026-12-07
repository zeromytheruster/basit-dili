"""Ağ eklentisi: basit HTTP istekleri ve dosya indirme."""
import math
import os
import tempfile
import urllib.request

from basit.eklenti import Eklenti
from basit.hata import BasitHata

KAYIT = Eklenti("ag", "İnternetten veri alma ve dosya indirme işlevleri")


def _zaman_asimi_kontrol(zaman_asimi, ad):
    if (not isinstance(zaman_asimi, (int, float)) or isinstance(zaman_asimi, bool)
            or zaman_asimi <= 0 or zaman_asimi > 3600
            or (isinstance(zaman_asimi, float) and not math.isfinite(zaman_asimi))):
        raise BasitHata(f"{ad}() zaman aşımı 0 ile 3600 saniye arasında olmalı", kod="BAS401")


@KAYIT.islev("ag_getir", "Verilen URL adresinden metin içeriğini getirir (HTTP GET)")
def _ag_getir(url, zaman_asimi=10):
    if not isinstance(url, str):
        raise BasitHata("ag_getir() URL olarak metin ister", kod="BAS404")
    _zaman_asimi_kontrol(zaman_asimi, "ag_getir")
    try:
        from basit import __version__
        istek = urllib.request.Request(url, headers={"User-Agent": f"Basit/{__version__}"})
        with urllib.request.urlopen(istek, timeout=zaman_asimi) as yanit:
            return yanit.read().decode("utf-8", errors="replace")
    except Exception as e:
        raise BasitHata(f"Ağ isteği başarısız ({url}): {e}", kod="BAS501")


@KAYIT.islev("ag_indir", "Dosyayı önce geçici dosyaya indirir, tamamlanınca hedefe taşır")
def _ag_indir(url, yol, zaman_asimi=30):
    if not isinstance(url, str) or not isinstance(yol, str):
        raise BasitHata("ag_indir() URL ve dosya yolu olarak metin ister", kod="BAS404")
    _zaman_asimi_kontrol(zaman_asimi, "ag_indir")
    if not url.strip() or not yol.strip():
        raise BasitHata("ag_indir() boş URL veya dosya yolu kabul etmez", kod="BAS404")
    gecici = None
    try:
        hedef = os.path.abspath(yol)
        klasor = os.path.dirname(hedef)
        fd, gecici = tempfile.mkstemp(
            prefix=".basit-indirme-", suffix=".tmp", dir=klasor
        )
        os.close(fd)
        from basit import __version__
        istek = urllib.request.Request(url, headers={"User-Agent": f"Basit/{__version__}"})
        with urllib.request.urlopen(istek, timeout=zaman_asimi) as yanit, open(gecici, "wb") as cikti:
            while True:
                parca = yanit.read(1024 * 1024)
                if not parca:
                    break
                cikti.write(parca)
        os.replace(gecici, hedef)
        return True
    except Exception as e:
        if gecici:
            try:
                os.remove(gecici)
            except OSError:
                pass
        raise BasitHata(f"Dosya indirilemedi ({url}): {e}", kod="BAS501")
