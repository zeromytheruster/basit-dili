"""Sistem eklentisi: ortam değişkenleri, komut çalıştırma ve platform bilgisi."""
import math
import os
import subprocess
import sys
import threading

from basit.eklenti import Eklenti
from basit.hata import BasitHata

KAYIT = Eklenti("sistem", "İşletim sistemi, ortam değişkenleri ve komut çalıştırma işlevleri")
MAX_KOMUT_CIKTISI = 1024 * 1024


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

    ciktilar = {"cikti": bytearray(), "hata": bytearray()}
    kirpildi = {"cikti": False, "hata": False}

    def akis_oku(akim, anahtar):
        try:
            while True:
                parca = akim.read(64 * 1024)
                if not parca:
                    break
                kalan = MAX_KOMUT_CIKTISI - len(ciktilar[anahtar])
                if kalan > 0:
                    ciktilar[anahtar].extend(parca[:kalan])
                if len(parca) > kalan:
                    kirpildi[anahtar] = True
        except (OSError, ValueError):
            pass

    def metne_cevir(anahtar):
        sonuc = ciktilar[anahtar].decode("utf-8", errors="replace")
        if kirpildi[anahtar]:
            sonuc += "\n[Çıktı 1 MiB sınırında kısaltıldı.]"
        return sonuc

    try:
        surec = subprocess.Popen(
            komut, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        okuyucular = [
            threading.Thread(target=akis_oku, args=(surec.stdout, "cikti"), daemon=True),
            threading.Thread(target=akis_oku, args=(surec.stderr, "hata"), daemon=True),
        ]
        for okuyucu in okuyucular:
            okuyucu.start()
        zaman_asimi_oldu = False
        try:
            kod = surec.wait(timeout=zaman_asimi)
        except subprocess.TimeoutExpired:
            zaman_asimi_oldu = True
            surec.kill()
            kod = surec.wait()
        for okuyucu in okuyucular:
            okuyucu.join(timeout=1)
        for okuyucu, akim in zip(okuyucular, (surec.stdout, surec.stderr)):
            if akim and not okuyucu.is_alive():
                akim.close()
        cikti = metne_cevir("cikti")
        hata = metne_cevir("hata")
        if zaman_asimi_oldu:
            hata = f"Komut {zaman_asimi} saniyede tamamlanmadığı için durduruldu.\n{hata}"
            kod = -1
        return {"kod": kod, "cikti": cikti, "hata": hata}
    except OSError as e:
        raise BasitHata(f"Komut çalıştırılamadı: {e}", kod="BAS501")
