"""Basit 1.2.4 koleksiyon ve metin işlevleri."""
import unicodedata

from basit.degerler import esit
from basit.eklenti import Eklenti, aktif_yorumlayici
from basit.hata import BasitHata

KAYIT = Eklenti("koleksiyon")


def _liste(x, ad):
    if not isinstance(x, list):
        raise BasitHata(f"{ad}() liste ister", kod="BAS404")


def _sozluk(x, ad):
    if not isinstance(x, dict):
        raise BasitHata(f"{ad}() sözlük ister", kod="BAS404")


def _metin(x, ad):
    if not isinstance(x, str):
        raise BasitHata(f"{ad}() metin ister", kod="BAS404")


def _adet(x, ad, en_az=0):
    if not isinstance(x, int) or isinstance(x, bool) or x < en_az:
        raise BasitHata(f"{ad}() en az {en_az} olan tam sayı ister", kod="BAS404")


@KAYIT.islev("liste_duz", "İç listeleri bir düzey açar.")
def liste_duz(liste):
    _liste(liste, "liste_duz")
    sonuc = []
    for x in liste:
        if isinstance(x, list):
            sonuc.extend(x)
        else:
            sonuc.append(x)
    return sonuc


@KAYIT.islev("liste_parcala", "Listeyi pozitif boyutlu parçalara ayırır.")
def liste_parcala(liste, boyut):
    _liste(liste, "liste_parcala")
    _adet(boyut, "liste_parcala", 1)
    return [liste[i:i + boyut] for i in range(0, len(liste), boyut)]


@KAYIT.islev("liste_say", "Eşit elemanların sayısını verir.")
def liste_say(liste, aranan):
    _liste(liste, "liste_say")
    return sum(esit(x, aranan) for x in liste)


@KAYIT.islev("liste_bul", "Koşulu sağlayan ilk elemanı, bulunamazsa bos verir.")
def liste_bul(liste, kosul):
    _liste(liste, "liste_bul")
    y = aktif_yorumlayici()
    for x in liste:
        if y.cagir(kosul, [x]):
            return x
    return None


@KAYIT.islev("liste_esle", "İki eşit uzunluklu listenin elemanlarını eşler.")
def liste_esle(a, b):
    _liste(a, "liste_esle")
    _liste(b, "liste_esle")
    if len(a) != len(b):
        raise BasitHata("liste_esle() eşit uzunlukta listeler ister", kod="BAS404")
    return [[x, y] for x, y in zip(a, b)]


@KAYIT.islev("liste_sirala_ile", "İşlevin ürettiği anahtara göre yeni liste sıralar.")
def liste_sirala_ile(liste, anahtar):
    _liste(liste, "liste_sirala_ile")
    y = aktif_yorumlayici()
    try:
        return sorted(liste, key=lambda x: y.cagir(anahtar, [x]))
    except TypeError:
        raise BasitHata("liste_sirala_ile() karşılaştırılabilir anahtarlar ister", kod="BAS401")


@KAYIT.islev("sozluk_birlestir", "İki sözlüğü birleştirir. Çakışmada ikinci değer kullanılır.")
def sozluk_birlestir(a, b):
    _sozluk(a, "sozluk_birlestir")
    _sozluk(b, "sozluk_birlestir")
    return {**a, **b}


@KAYIT.islev("sozluk_kopya", "Sözlüğün yüzeysel kopyasını verir.")
def sozluk_kopya(s):
    _sozluk(s, "sozluk_kopya")
    return s.copy()


@KAYIT.islev("sozluk_filtrele", "Anahtar ve değer alan işlevle sözlüğü filtreler.")
def sozluk_filtrele(s, kosul):
    _sozluk(s, "sozluk_filtrele")
    y = aktif_yorumlayici()
    return {k: v for k, v in s.items() if y.cagir(kosul, [k, v])}


@KAYIT.islev("sozluk_oge", "Sözlüğün anahtar ve değer çiftlerini listeler.")
def sozluk_oge(s):
    _sozluk(s, "sozluk_oge")
    return [[k, v] for k, v in s.items()]


@KAYIT.islev("metin_tekrarla", "Metni belirtilen sayıda tekrarlar.")
def metin_tekrarla(metin, sayi):
    _metin(metin, "metin_tekrarla")
    _adet(sayi, "metin_tekrarla")
    return metin * sayi


@KAYIT.islev("metin_normalize", "Metni Unicode NFC biçimine dönüştürür.")
def metin_normalize(metin):
    _metin(metin, "metin_normalize")
    return unicodedata.normalize("NFC", metin)


@KAYIT.islev("metin_sol_doldur", "Metni verilen karakterle soldan hedef uzunluğa doldurur.")
def metin_sol_doldur(metin, uzunluk, dolgu=" "):
    _metin(metin, "metin_sol_doldur")
    _adet(uzunluk, "metin_sol_doldur")
    if not isinstance(dolgu, str) or len(dolgu) != 1:
        raise BasitHata("Dolgu tek karakter olmalı", kod="BAS404")
    return metin.rjust(uzunluk, dolgu)


@KAYIT.islev("metin_sag_doldur", "Metni verilen karakterle sağdan hedef uzunluğa doldurur.")
def metin_sag_doldur(metin, uzunluk, dolgu=" "):
    _metin(metin, "metin_sag_doldur")
    _adet(uzunluk, "metin_sag_doldur")
    if not isinstance(dolgu, str) or len(dolgu) != 1:
        raise BasitHata("Dolgu tek karakter olmalı", kod="BAS404")
    return metin.ljust(uzunluk, dolgu)


@KAYIT.islev("metin_satirlar", "Metni Windows ve Unix satır sonlarını tanıyarak böler.")
def metin_satirlar(metin):
    _metin(metin, "metin_satirlar")
    return metin.splitlines()
