"""Yerleşik işlevler ve eklentiler (matematik, rastgele, dosya, zaman)."""

import math
import os
import random
import time

from basit.hata import BasitHata
from basit.degerler import anahtar_kontrol, goster, indeks_duzelt, sayi_mi, tur_adi

CEKIRDEK, MATEMATIK, RASTGELE, DOSYA, ZAMAN = {}, {}, {}, {}, {}
YORUM = [None]  # aktif yorumlayıcı (işlev alan yerleşikler için)


def ic(ad, sozluk=CEKIRDEK):
    def d(f):
        f.basit_ad = ad
        sozluk[ad] = f
        return f
    return d


# ---- giriş / çıkış ----
@ic("yaz")
def _yaz(*a):
    print(" ".join(goster(x) for x in a))


@ic("yaz_bitisik")
def _yaz_bitisik(*a):
    print(" ".join(goster(x) for x in a), end="", flush=True)


@ic("sor")
def _sor(soru=""):
    try:
        return input(goster(soru))
    except EOFError:
        raise BasitHata("Kullanıcıdan girdi alınamadı")


# ---- dönüşümler ----
@ic("sayi")
def _sayi(x):
    if sayi_mi(x):
        return x
    if isinstance(x, str):
        t = x.strip().replace(",", ".")
        try:
            return int(t)
        except ValueError:
            pass
        try:
            return float(t)
        except ValueError:
            pass
    raise BasitHata(f"{goster(x, True)} sayıya çevrilemedi")


@ic("tamsayi")
def _tamsayi(x):
    return int(_sayi(x))


@ic("metin")
def _metin(x):
    return goster(x)


@ic("tur")
def _tur(x):
    return tur_adi(x)


@ic("firlat")
def _firlat(mesaj):
    raise BasitHata(goster(mesaj))


# ---- liste / sözlük / metin ortak ----
@ic("uzunluk")
def _uzunluk(x):
    if isinstance(x, (str, list, dict)):
        return len(x)
    raise BasitHata("uzunluk() metin, liste ve sözlüklerde çalışır")


@ic("ekle")
def _ekle(liste, x):
    if not isinstance(liste, list):
        raise BasitHata("ekle() ilk değer olarak liste ister")
    liste.append(x)


@ic("sil")
def _sil(kap, anahtar):
    if isinstance(kap, dict):
        anahtar_kontrol(anahtar)
        if anahtar not in kap:
            raise BasitHata(f"Sözlükte {goster(anahtar, True)} anahtarı yok")
        return kap.pop(anahtar)
    if isinstance(kap, list):
        return kap.pop(indeks_duzelt(kap, anahtar))
    raise BasitHata("sil() liste veya sözlük ister")


@ic("al")
def _al(kap, anahtar, varsayilan=None):
    if isinstance(kap, dict):
        anahtar_kontrol(anahtar)
        return kap.get(anahtar, varsayilan)
    if isinstance(kap, list):
        try:
            return kap[indeks_duzelt(kap, anahtar)]
        except BasitHata:
            return varsayilan
    raise BasitHata("al() liste veya sözlük ister")


@ic("anahtarlar")
def _anahtarlar(s):
    if not isinstance(s, dict):
        raise BasitHata("anahtarlar() sözlük ister")
    return list(s.keys())


@ic("degerler")
def _degerler(s):
    if not isinstance(s, dict):
        raise BasitHata("degerler() sözlük ister")
    return list(s.values())


@ic("icerir")
def _icerir(kap, x):
    if isinstance(kap, str) and not isinstance(x, str):
        raise BasitHata("Metnin içinde sadece metin aranabilir")
    if isinstance(kap, dict):
        anahtar_kontrol(x)
    return x in kap


@ic("aralik")
def _aralik(a, b=None, adim=1):
    if b is None:
        a, b = 0, a
    for v in (a, b, adim):
        if not isinstance(v, int) or isinstance(v, bool):
            raise BasitHata("aralik() tam sayı ister")
    if adim == 0:
        raise BasitHata("aralik() adımı 0 olamaz")
    return list(range(a, b, adim))


@ic("sirala")
def _sirala(liste):
    return sorted(liste)


@ic("ters")
def _ters(x):
    return x[::-1]


@ic("dilim")
def _dilim(x, bas, son=None):
    return x[bas:son]


# ---- işlev alan işlevler ----
@ic("donustur")
def _donustur(liste, f):
    return [YORUM[0].cagir(f, [x]) for x in liste]


@ic("suz")
def _suz(liste, f):
    return [x for x in liste if YORUM[0].cagir(f, [x])]


@ic("indirge")
def _indirge(liste, f, ilk):
    sonuc = ilk
    for x in liste:
        sonuc = YORUM[0].cagir(f, [sonuc, x])
    return sonuc


# ---- sayılar ----
@ic("mutlak")
def _mutlak(x):
    return abs(x)


@ic("yuvarla")
def _yuvarla(x, n=0):
    k = 10 ** n
    r = math.copysign(math.floor(abs(x) * k + 0.5) / k, x)
    return int(r) if n == 0 else r


def _liste_ya_da_arg(a):
    if len(a) == 1 and isinstance(a[0], list):
        a = a[0]
    if not a:
        raise BasitHata("Boş değer listesi")
    return a


@ic("enbuyuk")
def _enbuyuk(*a):
    return max(_liste_ya_da_arg(a))


@ic("enkucuk")
def _enkucuk(*a):
    return min(_liste_ya_da_arg(a))


@ic("toplam")
def _toplam(liste):
    t = 0
    for x in liste:
        if not sayi_mi(x):
            raise BasitHata("toplam() sadece sayı listesiyle çalışır")
        t += x
    return t


# ---- metinler ----
@ic("birlestir")
def _birlestir(liste, ayirac=""):
    return goster(ayirac).join(goster(x) for x in liste)


@ic("bol")
def _bol(metin, ayirac=" "):
    if ayirac == "":
        return list(metin)
    return metin.split(ayirac)


@ic("degistir")
def _degistir(metin, eski, yeni):
    return metin.replace(eski, yeni)


@ic("kirp")
def _kirp(metin):
    return metin.strip()


@ic("baslar_mi")
def _baslar_mi(metin, on):
    return metin.startswith(on)


@ic("biter_mi")
def _biter_mi(metin, son):
    return metin.endswith(son)


@ic("bul")
def _bul(metin, alt):
    return metin.find(alt)


@ic("buyuk_harf")
def _buyuk(s):
    return s.replace("i", "İ").replace("ı", "I").upper()


@ic("kucuk_harf")
def _kucuk(s):
    return s.replace("I", "ı").replace("İ", "i").lower()


# ---- eklenti matematik ----
MATEMATIK["pi"] = math.pi
MATEMATIK["e"] = math.e


@ic("karekok", MATEMATIK)
def _karekok(x):
    if x < 0:
        raise BasitHata("Negatif sayının karekökü alınamaz")
    return math.sqrt(x)


ic("sin", MATEMATIK)(lambda x: math.sin(x))
ic("cos", MATEMATIK)(lambda x: math.cos(x))
ic("tan", MATEMATIK)(lambda x: math.tan(x))


@ic("log", MATEMATIK)
def _log(x, taban=None):
    if x <= 0:
        raise BasitHata("log() sadece pozitif sayılarla çalışır")
    return math.log(x) if taban is None else math.log(x, taban)


@ic("taban", MATEMATIK)
def _taban(x):
    return math.floor(x)


@ic("tavan", MATEMATIK)
def _tavan(x):
    return math.ceil(x)


@ic("faktoriyel", MATEMATIK)
def _faktoriyel(n):
    if not isinstance(n, int) or n < 0:
        raise BasitHata("faktoriyel() negatif olmayan tam sayı ister")
    return math.factorial(n)


# ---- eklenti rastgele ----
@ic("rastgele", RASTGELE)
def _rastgele(a, b):
    return random.randint(a, b)


@ic("sec", RASTGELE)
def _sec(liste):
    if not liste:
        raise BasitHata("sec() boş listeden seçemez")
    return random.choice(liste)


@ic("karistir", RASTGELE)
def _karistir(liste):
    k = list(liste)
    random.shuffle(k)
    return k


# ---- eklenti dosya ----
@ic("dosya_oku", DOSYA)
def _dosya_oku(yol):
    try:
        with open(yol, encoding="utf-8") as f:
            return f.read()
    except OSError:
        raise BasitHata(f"Dosya okunamadı: {goster(yol)}")


@ic("dosya_yaz", DOSYA)
def _dosya_yaz(yol, metin):
    try:
        with open(yol, "w", encoding="utf-8") as f:
            f.write(goster(metin))
    except OSError:
        raise BasitHata(f"Dosyaya yazılamadı: {goster(yol)}")


@ic("dosya_ekle", DOSYA)
def _dosya_ekle(yol, metin):
    try:
        with open(yol, "a", encoding="utf-8") as f:
            f.write(goster(metin))
    except OSError:
        raise BasitHata(f"Dosyaya yazılamadı: {goster(yol)}")


@ic("dosya_var_mi", DOSYA)
def _dosya_var_mi(yol):
    return os.path.exists(yol)


@ic("dosya_sil", DOSYA)
def _dosya_sil(yol):
    try:
        os.remove(yol)
    except OSError:
        raise BasitHata(f"Dosya silinemedi: {goster(yol)}")


# ---- eklenti zaman ----
@ic("simdi", ZAMAN)
def _simdi():
    return time.time()


@ic("bekle", ZAMAN)
def _bekle(saniye):
    time.sleep(saniye)


@ic("tarih", ZAMAN)
def _tarih():
    return time.strftime("%d.%m.%Y")


@ic("saat", ZAMAN)
def _saat():
    return time.strftime("%H:%M:%S")


MODULLER = {"matematik": MATEMATIK, "rastgele": RASTGELE,
            "dosya": DOSYA, "zaman": ZAMAN}
