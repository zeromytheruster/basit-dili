"""Örnek eklenti: selamlama işlevleri.

Basit'te kullanmak için:
    eklenti selamlama
    yaz(selamla('Ali'))
"""
from basit.eklenti import Eklenti

KAYIT = Eklenti("selamlama", "Örnek eklenti: selamlama ve sayma işlevleri")

KAYIT.sabit("tatli_kelime", "Merhaba", "Selamlamada kullanılan kelime")


@KAYIT.islev("selamla", "Verilen adı selamlar")
def _selamla(ad):
    return f"{KAYIT.sabitler['tatli_kelime']}, {ad}!"


@KAYIT.islev("kac_harf", "Adın kaç harften oluştuğunu verir")
def _kac_harf(ad):
    return len(ad)
