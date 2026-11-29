"""Sistem eklentisi: ortam değişkenleri, komut çalıştırma ve platform bilgisi."""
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


@KAYIT.islev("komut_calistir", "Sistem komutu çalıştırır; kod, cikti ve hata içeren sözlük verir")
def _komut_calistir(komut):
    if not isinstance(komut, str):
        raise BasitHata("komut_calistir() komut olarak metin ister", kod="BAS404")
    try:
        sonuc = subprocess.run(komut, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
        return {"kod": sonuc.returncode, "cikti": sonuc.stdout, "hata": sonuc.stderr}
    except OSError as e:
        raise BasitHata(f"Komut çalıştırılamadı: {e}", kod="BAS501")
