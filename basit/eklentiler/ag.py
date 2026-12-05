"""Ağ eklentisi: basit HTTP istekleri ve dosya indirme."""
import urllib.error
import urllib.request

from basit.eklenti import Eklenti
from basit.hata import BasitHata

KAYIT = Eklenti("ag", "İnternetten veri alma ve dosya indirme işlevleri")


@KAYIT.islev("ag_getir", "Verilen URL adresinden metin içeriğini getirir (HTTP GET)")
def _ag_getir(url, zaman_asimi=10):
    if not isinstance(url, str):
        raise BasitHata("ag_getir() URL olarak metin ister", kod="BAS404")
    try:
        from basit import __version__
        istek = urllib.request.Request(url, headers={"User-Agent": f"Basit/{__version__}"})
        with urllib.request.urlopen(istek, timeout=zaman_asimi) as yanit:
            return yanit.read().decode("utf-8", errors="replace")
    except Exception as e:
        raise BasitHata(f"Ağ isteği başarısız ({url}): {e}", kod="BAS501")


@KAYIT.islev("ag_indir", "Verilen URL adresindeki dosyayı belirtilen yola indirir")
def _ag_indir(url, yol):
    if not isinstance(url, str) or not isinstance(yol, str):
        raise BasitHata("ag_indir() URL ve dosya yolu olarak metin ister", kod="BAS404")
    try:
        urllib.request.urlretrieve(url, yol)
        return True
    except Exception as e:
        raise BasitHata(f"Dosya indirilemedi ({url}): {e}", kod="BAS501")
