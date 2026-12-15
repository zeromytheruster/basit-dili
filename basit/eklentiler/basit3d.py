"""Basit3D: sade sahne tanımı, 3B matematik ve isteğe bağlı Panda3D çizimi."""
import math

from basit.degerler import sayi_mi
from basit.eklenti import Eklenti
from basit.hata import BasitHata

KAYIT = Eklenti("basit3d", "Basit3D sahneleri, şekiller, animasyonlar ve 3B matematik")
_SAHNE = {"baslik": "Basit3D", "genislik": 960, "yukseklik": 640,
          "arka_plan": "#20283b", "varliklar": {}, "animasyonlar": []}
_RENKLER = {
    "beyaz": "#f5f5f5", "siyah": "#171717", "kirmizi": "#ef4444",
    "yesil": "#22c55e", "mavi": "#3b82f6", "sari": "#facc15",
    "turuncu": "#f97316", "mor": "#a855f7", "turkuaz": "#14b8a6",
    "gri": "#9ca3af",
}


def _sayi(x, ad):
    if not sayi_mi(x):
        raise BasitHata(f"{ad} sonlu bir sayı olmalı", kod="BAS404")
    try:
        sonuc = float(x)
    except (OverflowError, ValueError):
        raise BasitHata(f"{ad} sonlu bir sayı olmalı", kod="BAS404")
    if not math.isfinite(sonuc):
        raise BasitHata(f"{ad} sonlu bir sayı olmalı", kod="BAS404")
    return sonuc


def _ad(ad):
    if not isinstance(ad, str) or not ad.strip():
        raise BasitHata("3B nesne adı boş olmayan bir metin olmalı", kod="BAS404")
    return ad.strip()


def _renk(renk):
    if not isinstance(renk, str):
        raise BasitHata("Renk adı veya #RRGGBB biçiminde renk metni gerekli", kod="BAS404")
    sonuc = _RENKLER.get(renk.casefold(), renk)
    if len(sonuc) != 7 or sonuc[0] != "#":
        raise BasitHata(f"Bilinmeyen renk: {renk}", kod="BAS404")
    try:
        int(sonuc[1:], 16)
    except ValueError:
        raise BasitHata(f"Geçersiz renk: {renk}", kod="BAS404")
    return sonuc


@KAYIT.islev("sahne", "Pencere başlığını, boyutunu ve arka planını ayarlar")
def _sahne(baslik="Basit3D", genislik=960, yukseklik=640, arka_plan="#20283b"):
    if not isinstance(baslik, str) or not baslik.strip():
        raise BasitHata("sahne() başlık olarak boş olmayan metin ister", kod="BAS404")
    for deger, ad in ((genislik, "genişlik"), (yukseklik, "yükseklik")):
        if not isinstance(deger, int) or isinstance(deger, bool) or not 240 <= deger <= 3840:
            raise BasitHata(f"Pencere {ad} değeri 240 ile 3840 arasında tam sayı olmalı", kod="BAS404")
    arka_plan = _renk(arka_plan)
    _SAHNE.clear()
    _SAHNE.update(baslik=baslik.strip(), genislik=genislik,
                  yukseklik=yukseklik, arka_plan=arka_plan,
                  varliklar={}, animasyonlar=[])
    return True


def _nesne(tur, ad, x, y, z, renk, boyut):
    ad = _ad(ad)
    if ad in _SAHNE["varliklar"]:
        raise BasitHata(f"'{ad}' adlı 3B nesne zaten var", kod="BAS404")
    konum = [_sayi(v, "Konum") for v in (x, y, z)]
    boyutlar = [_sayi(v, "Boyut") for v in boyut]
    if any(v <= 0 for v in boyutlar):
        raise BasitHata("3B nesne boyutları sıfırdan büyük olmalı", kod="BAS404")
    _SAHNE["varliklar"][ad] = {
        "tur": tur, "ad": ad, "konum": konum, "donus": [0.0, 0.0, 0.0],
        "olcek": boyutlar, "renk": _renk(renk),
    }
    return ad


@KAYIT.islev("kutu", "Genişliği, yüksekliği ve derinliği olan bir kutu oluşturur")
def _kutu(ad, x=0, y=0, z=0, renk="mavi", en=1, yukseklik=1, derinlik=1):
    return _nesne("kutu", ad, x, y, z, renk, (en, yukseklik, derinlik))


@KAYIT.islev("kure", "Yarıçapı 1 olan küre oluşturur; boyutuyla ölçeklenebilir")
def _kure(ad, x=0, y=0, z=0, renk="turuncu", boyut=1):
    return _nesne("kure", ad, x, y, z, renk, (boyut, boyut, boyut))


@KAYIT.islev("zemin", "Yatay bir zemin oluşturur")
def _zemin(ad="zemin", y=0, boyut=10, renk="gri"):
    boyut = _sayi(boyut, "Zemin boyutu")
    return _nesne("zemin", ad, 0, 0, y, renk, (boyut, boyut, 0.05))


def _varlik_bul(ad):
    ad = _ad(ad)
    try:
        return _SAHNE["varliklar"][ad]
    except KeyError:
        raise BasitHata(f"'{ad}' adlı 3B nesne bulunamadı", kod="BAS201")


@KAYIT.islev("konum", "Bir nesnenin x, y, z konumunu değiştirir")
def _konum(ad, x, y, z):
    _varlik_bul(ad)["konum"] = [_sayi(v, "Konum") for v in (x, y, z)]
    return True


@KAYIT.islev("donus", "Bir nesnenin x, y, z dönüşünü derece cinsinden ayarlar")
def _donus(ad, x, y, z):
    _varlik_bul(ad)["donus"] = [_sayi(v, "Dönüş") for v in (x, y, z)]
    return True


@KAYIT.islev("olcek", "Bir nesnenin boyutunu x, y, z yönlerinde ayarlar")
def _olcek(ad, x, y=None, z=None):
    y = x if y is None else y
    z = x if z is None else z
    yeni = [_sayi(v, "Ölçek") for v in (x, y, z)]
    if any(v <= 0 for v in yeni):
        raise BasitHata("Ölçek sıfırdan büyük olmalı", kod="BAS404")
    _varlik_bul(ad)["olcek"] = yeni
    return True


@KAYIT.islev("animasyon", "Nesneyi konumda, dönüşte veya ölçekte hedefe taşır")
def _animasyon(ad, ozellik, x, y, z, saniye=1):
    _varlik_bul(ad)
    if ozellik not in ("konum", "donus", "olcek"):
        raise BasitHata("Animasyon özelliği konum, donus veya olcek olmalı", kod="BAS404")
    hedef = [_sayi(v, "Animasyon hedefi") for v in (x, y, z)]
    sure = _sayi(saniye, "Animasyon süresi")
    if sure <= 0 or sure > 3600:
        raise BasitHata("Animasyon süresi 0 ile 3600 saniye arasında olmalı", kod="BAS404")
    if ozellik == "olcek" and any(v <= 0 for v in hedef):
        raise BasitHata("Animasyon ölçeği sıfırdan büyük olmalı", kod="BAS404")
    _SAHNE["animasyonlar"].append(
        {"ad": ad, "ozellik": ozellik, "hedef": hedef, "saniye": sure}
    )
    return True


@KAYIT.islev("vektor_uzunlugu", "3B vektörün uzunluğunu hesaplar")
def _vektor_uzunlugu(x, y, z):
    return math.sqrt(sum(_sayi(v, "Vektör") ** 2 for v in (x, y, z)))


@KAYIT.islev("mesafe3", "İki 3B nokta arasındaki uzaklığı hesaplar")
def _mesafe3(x1, y1, z1, x2, y2, z2):
    return math.sqrt(sum((_sayi(b, "Nokta") - _sayi(a, "Nokta")) ** 2
                         for a, b in zip((x1, y1, z1), (x2, y2, z2))))


@KAYIT.islev("basit3d_oynat", "Sahneyi 3B pencerede açar (Panda3D gerekir)")
def _oynat():
    try:
        from basit.basit3d_motor import sahneyi_goster
        sahneyi_goster(_SAHNE)
    except ImportError as e:
        raise BasitHata(
            "Basit3D görüntüleyicisi kurulu değil. Basit kaynak kodunu çalıştırdığınız "
            "Python 3.12–3.14 ortamında "
            "'python -m pip install -r basit3d-gereksinimler.txt' komutunu çalıştırın.", kod="BAS501"
        ) from e
    except BasitHata:
        raise
    except Exception as e:
        raise BasitHata(f"Basit3D penceresi açılamadı: {e}", kod="BAS501") from e
    return True


@KAYIT.islev("basit3d_sahne", "Oluşturulan sahnenin nesne adlarını verir")
def _sahne_ozeti():
    return list(_SAHNE["varliklar"])
