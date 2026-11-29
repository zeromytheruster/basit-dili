"""Zaman eklentisi."""
import time

from basit.degerler import sayi_mi
from basit.eklenti import Eklenti
from basit.hata import BasitHata

KAYIT = Eklenti("zaman", "Zaman, tarih ve bekleme işlevleri")


@KAYIT.islev("simdi", "Şu anki zamanı saniye cinsinden verir (süre ölçmek için)")
def _simdi():
    return time.time()


@KAYIT.islev("bekle", "Belirtilen saniye kadar bekler")
def _bekle(saniye):
    if not sayi_mi(saniye) or saniye < 0:
        raise BasitHata("bekle() negatif olmayan bir sayı ister", kod="BAS404")
    time.sleep(saniye)


@KAYIT.islev("tarih", "Bugünün tarihini gün.ay.yıl biçiminde verir")
def _tarih():
    return time.strftime("%d.%m.%Y")


@KAYIT.islev("saat", "Şu anki saati saat:dakika:saniye biçiminde verir")
def _saat():
    return time.strftime("%H:%M:%S")
