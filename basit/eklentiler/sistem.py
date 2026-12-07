"""Sistem eklentisi: ortam değişkenleri, komut çalıştırma ve platform bilgisi."""
import math
import os
import subprocess
import sys

from basit.eklenti import Eklenti
from basit.hata import BasitHata

KAYIT = Eklenti("sistem", "İşletim sistemi, ortam değişkenleri ve komut çalıştırma işlevleri")


@KAYIT.islev("isletim_sistemi", "Çalışılan işletim sisteminin adını verir (win32, linux, darwin)")
def _isletim_sistemi():
    return sys.platform


@KAYIT.islev("ortam_degiskeni", "Ortam değişkeninin değerini verir, yoksa varsayılanı döndürür")
def _ortam_degiskeni(ad, varsayilan=None):
    if not isinstance(ad, str):
        raise BasitHata("ortam_degiskeni() değişken adı olarak metin ister", kod="BAS404")
    return os.environ.get(ad, varsayilan)


@KAYIT.islev("argumanlar", "Komut satırından verilen argümanları liste olarak verir")
def _argumanlar():
    return list(sys.argv[1:])


@KAYIT.islev("komut_calistir", "Sistem komutunu en fazla belirtilen süre çalıştırır; kod, cikti ve hata verir")
def _komut_calistir(komut, zaman_asimi=30):
    if not isinstance(komut, str):
        raise BasitHata("komut_calistir() komut olarak metin ister", kod="BAS404")
    if (not isinstance(zaman_asimi, (int, float)) or isinstance(zaman_asimi, bool)
            or zaman_asimi <= 0 or zaman_asimi > 3600
            or (isinstance(zaman_asimi, float) and not math.isfinite(zaman_asimi))):
        raise BasitHata("komut_calistir() zaman aşımı 0 ile 3600 saniye arasında olmalı", kod="BAS401")

    def metne_cevir(deger):
        if isinstance(deger, bytes):
            return deger.decode("utf-8", errors="replace")
        return deger or ""

    try:
        sonuc = subprocess.run(
            komut, shell=True, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=zaman_asimi,
        )
        return {"kod": sonuc.returncode, "cikti": sonuc.stdout, "hata": sonuc.stderr}
    except subprocess.TimeoutExpired as e:
        return {
            "kod": -1,
            "cikti": metne_cevir(e.stdout),
            "hata": f"Komut {zaman_asimi} saniyede tamamlanmadığı için durduruldu.\n{metne_cevir(e.stderr)}",
        }
    except OSError as e:
        raise BasitHata(f"Komut çalıştırılamadı: {e}", kod="BAS501")
