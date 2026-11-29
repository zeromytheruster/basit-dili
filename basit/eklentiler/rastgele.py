"""Rastgelelik eklentisi."""
import random

from basit.eklenti import Eklenti
from basit.hata import BasitHata

KAYIT = Eklenti("rastgele", "Rastgele sayı ve rastgele seçim işlevleri")


@KAYIT.islev("rastgele", "a ile b arasında (ikisi dahil) rastgele tam sayı verir")
def _rastgele(a, b):
    if not isinstance(a, int) or isinstance(a, bool) or not isinstance(b, int) or isinstance(b, bool):
        raise BasitHata("rastgele() tam sayı ister", kod="BAS404")
    if a > b:
        raise BasitHata("rastgele() için ilk sayı ikinciden büyük olamaz", kod="BAS401")
    return random.randint(a, b)


@KAYIT.islev("sec", "Listeden rastgele bir eleman seçer")
def _sec(liste):
    if not isinstance(liste, (list, str)):
        raise BasitHata("sec() liste veya metin ister", kod="BAS404")
    if not liste:
        raise BasitHata("sec() boş listeden seçemez", kod="BAS401")
    return random.choice(liste)


@KAYIT.islev("karistir", "Listenin karıştırılmış bir kopyasını verir")
def _karistir(liste):
    if not isinstance(liste, list):
        raise BasitHata("karistir() liste ister", kod="BAS404")
    kopya = list(liste)
    random.shuffle(kopya)
    return kopya
