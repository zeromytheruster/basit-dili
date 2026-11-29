"""Matematik eklentisi: sabitler ve matematik işlevleri."""
import math

from basit.degerler import sayi_mi
from basit.eklenti import Eklenti
from basit.hata import BasitHata

KAYIT = Eklenti("matematik", "Sabitler (pi, e) ve matematik işlevleri")

KAYIT.sabit("pi", math.pi, "Pi sayısı (3.14159...)")
KAYIT.sabit("e", math.e, "Euler sayısı (2.71828...)")


def _sayi_kontrol(x, ad):
    if not sayi_mi(x):
        raise BasitHata(f"{ad}() sadece sayı ile çalışır", kod="BAS404")


@KAYIT.islev("karekok", "Bir sayının karekökünü alır. Negatif sayıda hata verir.")
def _karekok(x):
    _sayi_kontrol(x, "karekok")
    if x < 0:
        raise BasitHata("Negatif sayının karekökü alınamaz", kod="BAS401")
    return math.sqrt(x)


@KAYIT.islev("sin", "Sinüs (radyan cinsinden)")
def _sin(x):
    _sayi_kontrol(x, "sin")
    return math.sin(x)


@KAYIT.islev("cos", "Kosinüs (radyan cinsinden)")
def _cos(x):
    _sayi_kontrol(x, "cos")
    return math.cos(x)


@KAYIT.islev("tan", "Tanjant (radyan cinsinden)")
def _tan(x):
    _sayi_kontrol(x, "tan")
    return math.tan(x)


@KAYIT.islev("log", "Logaritma. log(x) doğal logaritma, log(x, taban) belirtilen tabanda.")
def _log(x, taban=None):
    _sayi_kontrol(x, "log")
    if x <= 0:
        raise BasitHata("log() sadece pozitif sayılarla çalışır", kod="BAS404")
    if taban is not None:
        _sayi_kontrol(taban, "log")
        if taban <= 0 or taban == 1:
            raise BasitHata("log() tabanı 1'den farklı pozitif sayı olmalı", kod="BAS401")
        return math.log(x, taban)
    return math.log(x)


@KAYIT.islev("taban", "Sayıyı aşağı yuvarlar (tam sayı)")
def _taban(x):
    _sayi_kontrol(x, "taban")
    return math.floor(x)


@KAYIT.islev("tavan", "Sayıyı yukarı yuvarlar (tam sayı)")
def _tavan(x):
    _sayi_kontrol(x, "tavan")
    return math.ceil(x)


@KAYIT.islev("faktoriyel", "Negatif olmayan tam sayının faktöriyelini verir")
def _faktoriyel(n):
    if not isinstance(n, int) or isinstance(n, bool) or n < 0:
        raise BasitHata("faktoriyel() negatif olmayan tam sayı ister", kod="BAS404")
    return math.factorial(n)
