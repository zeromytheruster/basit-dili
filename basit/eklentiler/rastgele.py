"""Rastgelelik eklentisi."""
import random

from basit.eklenti import Eklenti
from basit.hata import BasitHata

KAYIT = Eklenti("rastgele", "Rastgele sayı ve rastgele seçim işlevleri")


@KAYIT.islev("rastgele", "a ile b arasında (ikisi dahil) rastgele tam sayı verir")
def _rastgele(a, b):
    return random.randint(a, b)


@KAYIT.islev("sec", "Listeden rastgele bir eleman seçer")
def _sec(liste):
    if not liste:
        raise BasitHata("sec() boş listeden seçemez")
    return random.choice(liste)


@KAYIT.islev("karistir", "Listenin karıştırılmış bir kopyasını verir")
def _karistir(liste):
    kopya = list(liste)
    random.shuffle(kopya)
    return kopya
