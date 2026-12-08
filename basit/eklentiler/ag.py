"""Ağ eklentisi: basit HTTP istekleri ve dosya indirme."""
import math
import os
import tempfile
import time
import urllib.request

from basit.eklenti import Eklenti
from basit.hata import BasitHata

KAYIT = Eklenti("ag", "İnternetten veri alma ve dosya indirme işlevleri")
MAX_METIN_BOYUTU = 16 * 1024 * 1024
MAX_INDIRME_BOYUTU = 512 * 1024 * 1024


def _zaman_asimi_kontrol(zaman_asimi, ad):
    if (not isinstance(zaman_asimi, (int, float)) or isinstance(zaman_asimi, bool)
            or zaman_asimi <= 0 or zaman_asimi > 3600
            or (isinstance(zaman_asimi, float) and not math.isfinite(zaman_asimi))):
        raise BasitHata(f"{ad}() zaman aşımı 0 ile 3600 saniye arasında olmalı", kod="BAS401")


def _boyut_siniri_kontrol(en_fazla_boyut, varsayilan_sinir, ad):
    if (not isinstance(en_fazla_boyut, int) or isinstance(en_fazla_boyut, bool)
            or en_fazla_boyut <= 0 or en_fazla_boyut > varsayilan_sinir):
        raise BasitHata(
            f"{ad}() boyut sınırı 1 ile {varsayilan_sinir} bayt arasında tam sayı olmalı",
            kod="BAS401",
        )


def _sure_siniri_kontrol(baslangic, zaman_asimi, ad):
    if time.monotonic() - baslangic >= zaman_asimi:
        raise BasitHata(f"{ad}() toplam {zaman_asimi} saniyelik süre sınırını aştı", kod="BAS501")


@KAYIT.islev("ag_getir", "Metin yanıtını varsayılan 16 MiB sınırıyla getirir (HTTP GET)")
def _ag_getir(url, zaman_asimi=10, en_fazla_boyut=MAX_METIN_BOYUTU):
    if not isinstance(url, str):
        raise BasitHata("ag_getir() URL olarak metin ister", kod="BAS404")
    _zaman_asimi_kontrol(zaman_asimi, "ag_getir")
    _boyut_siniri_kontrol(en_fazla_boyut, MAX_METIN_BOYUTU, "ag_getir")
    try:
        baslangic = time.monotonic()
        from basit import __version__
        istek = urllib.request.Request(url, headers={"User-Agent": f"Basit/{__version__}"})
        with urllib.request.urlopen(istek, timeout=min(zaman_asimi, 30)) as yanit:
            veri = bytearray()
            while True:
                _sure_siniri_kontrol(baslangic, zaman_asimi, "ag_getir")
                parca = yanit.read(min(64 * 1024, en_fazla_boyut - len(veri) + 1))
                _sure_siniri_kontrol(baslangic, zaman_asimi, "ag_getir")
                if not parca:
                    break
                if len(veri) + len(parca) > en_fazla_boyut:
                    raise BasitHata(
                        f"ag_getir() yanıtı {en_fazla_boyut} bayt sınırını aşıyor", kod="BAS501"
                    )
                veri.extend(parca)
            return bytes(veri).decode("utf-8", errors="replace")
    except BasitHata:
        raise
    except Exception as e:
        raise BasitHata(f"Ağ isteği başarısız ({url}): {e}", kod="BAS501")


@KAYIT.islev("ag_indir", "En fazla 512 MiB dosyayı geçici dosyaya indirip tamamlanınca hedefe taşır")
def _ag_indir(url, yol, zaman_asimi=30, en_fazla_boyut=MAX_INDIRME_BOYUTU):
    if not isinstance(url, str) or not isinstance(yol, str):
        raise BasitHata("ag_indir() URL ve dosya yolu olarak metin ister", kod="BAS404")
    _zaman_asimi_kontrol(zaman_asimi, "ag_indir")
    _boyut_siniri_kontrol(en_fazla_boyut, MAX_INDIRME_BOYUTU, "ag_indir")
    if not url.strip() or not yol.strip():
        raise BasitHata("ag_indir() boş URL veya dosya yolu kabul etmez", kod="BAS404")
    gecici = None
    try:
        baslangic = time.monotonic()
        hedef = os.path.abspath(yol)
        klasor = os.path.dirname(hedef)
        fd, gecici = tempfile.mkstemp(
            prefix=".basit-indirme-", suffix=".tmp", dir=klasor
        )
        os.close(fd)
        from basit import __version__
        istek = urllib.request.Request(url, headers={"User-Agent": f"Basit/{__version__}"})
        with urllib.request.urlopen(istek, timeout=min(zaman_asimi, 30)) as yanit, open(gecici, "wb") as cikti:
            toplam = 0
            while True:
                _sure_siniri_kontrol(baslangic, zaman_asimi, "ag_indir")
                parca = yanit.read(min(1024 * 1024, en_fazla_boyut - toplam + 1))
                _sure_siniri_kontrol(baslangic, zaman_asimi, "ag_indir")
                if not parca:
                    break
                toplam += len(parca)
                if toplam > en_fazla_boyut:
                    raise OSError(f"Dosya {en_fazla_boyut} bayt boyut sınırını aşıyor.")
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
