"""Matematik eklentisi: sabitler ve matematik işlevleri."""
import math

from basit.eklenti import Eklenti
from basit.hata import BasitHata

KAYIT = Eklenti("matematik", "Sabitler (pi, e) ve matematik işlevleri")

KAYIT.sabit("pi", math.pi, "Pi sayısı (3.14159...)")
KAYIT.sabit("e", math.e, "Euler sayısı (2.71828...)")


@KAYIT.islev("karekok", "Bir sayının karekökünü alır. Negatif sayıda hata verir.")
def _karekok(x):
    if x < 0:
        raise BasitHata("Negatif sayının karekökü alınamaz")
    return math.sqrt(x)


@KAYIT.islev("sin", "Sinüs (radyan cinsinden)")
def _sin(x):
    return math.sin(x)


@KAYIT.islev("cos", "Kosinüs (radyan cinsinden)")
def _cos(x):
    return math.cos(x)


@KAYIT.islev("tan", "Tanjant (radyan cinsinden)")
def _tan(x):
    return math.tan(x)


@KAYIT.islev("log", "Logaritma. log(x) doğal logaritma, log(x, taban) belirtilen tabanda.")
def _log(x, taban=None):
    if x <= 0:
        raise BasitHata("log() sadece pozitif sayılarla çalışır")
    return math.log(x) if taban is None else math.log(x, taban)


@KAYIT.islev("taban", "Sayıyı aşağı yuvarlar (tam sayı)")
def _taban(x):
    return math.floor(x)


@KAYIT.islev("tavan", "Sayıyı yukarı yuvarlar (tam sayı)")
def _tavan(x):
    return math.ceil(x)


@KAYIT.islev("faktoriyel", "Negatif olmayan tam sayının faktöriyelini verir")
def _faktoriyel(n):
    if not isinstance(n, int) or n < 0:
        raise BasitHata("faktoriyel() negatif olmayan tam sayı ister")
    return math.factorial(n)
