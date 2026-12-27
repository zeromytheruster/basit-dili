"""Çekirdek: her programda eklenti yüklemeden hazır bulunan işlevler.

Eklenti gerektiren işlevler (matematik, rastgele, dosya, zaman) basit/eklentiler/
altındadır. Yeni çekirdek işlevi eklemek çoğu zaman gerekmez: bir eklenti yaz.
"""
import math

from basit.degerler import anahtar_kontrol, goster, indeks_duzelt, sayi_mi, tur_adi
from basit.eklenti import Eklenti, aktif_yorumlayici
from basit.eklentiler import YERLESIK
from basit.hata import BasitHata

KAYIT = Eklenti("cekirdek", "Her programda hazır işlevler")


# ---- giriş / çıkış ----
@KAYIT.islev("yaz", "Değerleri boşlukla ayırıp ekrana yazar, sonunda satır sonu koyar")
def _yaz(*a):
    print(" ".join(goster(x) for x in a))


@KAYIT.islev("yaz_bitisik", "Değerleri ekrana yazar, sonunda satır sonu koymaz")
def _yaz_bitisik(*a):
    print(" ".join(goster(x) for x in a), end="", flush=True)


@KAYIT.islev("sor", "Ekrana soru yazar ve kullanıcının girdiğini metin olarak verir")
def _sor(soru=""):
    try:
        return input(goster(soru))
    except EOFError:
        raise BasitHata("Kullanıcıdan girdi alınamadı")


# ---- dönüşümler ----
@KAYIT.islev("sayi", "Metni ya da değeri sayıya çevirir. Virgüllü yazımı da kabul eder (4,5)")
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


@KAYIT.islev("tamsayi", "Değeri tam sayıya çevirir, ondalık kısmı atar")
def _tamsayi(x):
    return int(_sayi(x))


@KAYIT.islev("metin", "Değeri metne çevirir")
def _metin(x):
    return goster(x)


@KAYIT.islev("tur", "Değerin türünü verir: sayi, metin, mantik, liste, sozluk, bos, islev")
def _tur(x):
    return tur_adi(x)


@KAYIT.islev("firlat", "Verilen mesajla bir hata üretir. dene/yakala ile yakalanabilir")
def _firlat(mesaj):
    raise BasitHata(goster(mesaj))


# ---- liste / sözlük / metin ortak ----
@KAYIT.islev("uzunluk", "Metin, liste ya da sözlüğün eleman sayısını verir")
def _uzunluk(x):
    if isinstance(x, (str, list, dict)):
        return len(x)
    raise BasitHata("uzunluk() metin, liste ve sözlüklerde çalışır", kod="BAS404")


@KAYIT.islev("ekle", "Listenin sonuna bir eleman ekler")
def _ekle(liste, x):
    if not isinstance(liste, list):
        raise BasitHata("ekle() ilk değer olarak liste ister", kod="BAS404")
    liste.append(x)


@KAYIT.islev("sil", "Listeden sıradaki elemanı ya da sözlükten anahtarı siler, silineni verir")
def _sil(kap, anahtar):
    if isinstance(kap, dict):
        anahtar_kontrol(anahtar)
        if anahtar not in kap:
            raise BasitHata(f"Sözlükte {goster(anahtar, True)} anahtarı yok", kod="BAS301")
        return kap.pop(anahtar)
    if isinstance(kap, list):
        return kap.pop(indeks_duzelt(kap, anahtar))
    raise BasitHata("sil() liste veya sözlük ister", kod="BAS404")


@KAYIT.islev("al", "Liste ya da sözlükten eleman alır. Bulunamazsa üçüncü değeri verir")
def _al(kap, anahtar, varsayilan=None):
    if isinstance(kap, dict):
        anahtar_kontrol(anahtar)
        return kap.get(anahtar, varsayilan)
    if isinstance(kap, list):
        try:
            return kap[indeks_duzelt(kap, anahtar)]
        except BasitHata:
            return varsayilan
    raise BasitHata("al() liste veya sözlük ister", kod="BAS404")


@KAYIT.islev("anahtarlar", "Sözlüğün anahtarlarını liste olarak verir")
def _anahtarlar(s):
    if not isinstance(s, dict):
        raise BasitHata("anahtarlar() sözlük ister", kod="BAS404")
    return list(s.keys())


@KAYIT.islev("degerler", "Sözlüğün değerlerini liste olarak verir")
def _degerler(s):
    if not isinstance(s, dict):
        raise BasitHata("degerler() sözlük ister", kod="BAS404")
    return list(s.values())


@KAYIT.islev("icerir", "Metin, liste ya da sözlükte bir değerin olup olmadığını söyler")
def _icerir(kap, x):
    if isinstance(kap, str) and not isinstance(x, str):
        raise BasitHata("Metnin içinde sadece metin aranabilir")
    if isinstance(kap, dict):
        anahtar_kontrol(x)
    return x in kap


@KAYIT.islev("aralik", "Sayı dizisi üretir: aralik(n), aralik(a, b), aralik(a, b, adim)")
def _aralik(a, b=None, adim=1):
    if b is None:
        a, b = 0, a
    for v in (a, b, adim):
        if not isinstance(v, int) or isinstance(v, bool):
            raise BasitHata("aralik() tam sayı ister")
    if adim == 0:
        raise BasitHata("aralik() adımı 0 olamaz")
    return list(range(a, b, adim))


def _tam_sayi_mi(x):
    return isinstance(x, int) and not isinstance(x, bool)


def _metin_mi(x, ad):
    if not isinstance(x, str):
        raise BasitHata(f"{ad}() metin ister", kod="BAS404")


@KAYIT.islev("sirala", "Listenin küçükten büyüğe sıralanmış kopyasını verir")
def _sirala(liste):
    if not isinstance(liste, list):
        raise BasitHata("sirala() liste ister", kod="BAS404")
    try:
        return sorted(liste)
    except TypeError:
        raise BasitHata("sirala() farklı türdeki elemanları sıralayamaz", kod="BAS401")


@KAYIT.islev("ters", "Metin ya da listenin ters çevrilmiş kopyasını verir")
def _ters(x):
    if not isinstance(x, (str, list)):
        raise BasitHata("ters() metin veya liste ister", kod="BAS404")
    return x[::-1]


@KAYIT.islev("dilim", "Metin ya da listenin parçasını alır: dilim(x, baslangic, bitis)")
def _dilim(x, bas, son=None):
    if not isinstance(x, (str, list)):
        raise BasitHata("dilim() metin veya liste ister", kod="BAS404")
    if not _tam_sayi_mi(bas) or (son is not None and not _tam_sayi_mi(son)):
        raise BasitHata("dilim() başlangıç ve bitiş için tam sayı ister", kod="BAS401")
    return x[bas:son]


# ---- işlev alan işlevler ----
@KAYIT.islev("donustur", "Listedeki her elemana işlevi uygular, sonuçların listesini verir")
def _donustur(liste, f):
    if not isinstance(liste, list):
        raise BasitHata("donustur() ilk değer olarak liste ister", kod="BAS404")
    y = aktif_yorumlayici()
    return [y.cagir(f, [x]) for x in liste]


@KAYIT.islev("suz", "Listeden işlevin doğru döndürdüğü elemanları seçer")
def _suz(liste, f):
    if not isinstance(liste, list):
        raise BasitHata("suz() ilk değer olarak liste ister", kod="BAS404")
    y = aktif_yorumlayici()
    return [x for x in liste if y.cagir(f, [x])]


@KAYIT.islev("indirge", "Listeyi tek değere indirir: indirge(liste, islev, baslangic)")
def _indirge(liste, f, ilk):
    if not isinstance(liste, list):
        raise BasitHata("indirge() ilk değer olarak liste ister", kod="BAS404")
    y = aktif_yorumlayici()
    sonuc = ilk
    for x in liste:
        sonuc = y.cagir(f, [sonuc, x])
    return sonuc


# ---- sayılar ----
@KAYIT.islev("mutlak", "Sayının mutlak değerini verir")
def _mutlak(x):
    if not sayi_mi(x):
        raise BasitHata("mutlak() sayı ister", kod="BAS404")
    return abs(x)


@KAYIT.islev("yuvarla", "Sayıyı n ondalık basamağa yuvarlar (varsayılan 0)")
def _yuvarla(x, n=0):
    if not sayi_mi(x):
        raise BasitHata("yuvarla() sayı ister", kod="BAS404")
    if not _tam_sayi_mi(n):
        raise BasitHata("yuvarla() basamak sayısı olarak tam sayı ister", kod="BAS401")
    k = 10 ** n
    r = math.copysign(math.floor(abs(x) * k + 0.5) / k, x)
    return int(r) if n == 0 else r


def _liste_ya_da_arg(a):
    if len(a) == 1 and isinstance(a[0], list):
        a = a[0]
    if not a:
        raise BasitHata("Boş değer listesi")
    return a


@KAYIT.islev("enbuyuk", "Verilen değerlerin ya da listenin en büyüğünü verir")
def _enbuyuk(*a):
    return max(_liste_ya_da_arg(a))


@KAYIT.islev("enkucuk", "Verilen değerlerin ya da listenin en küçüğünü verir")
def _enkucuk(*a):
    return min(_liste_ya_da_arg(a))


@KAYIT.islev("toplam", "Sayı listesinin toplamını verir")
def _toplam(liste):
    if not isinstance(liste, list):
        raise BasitHata("toplam() sadece sayı listesiyle çalışır", kod="BAS404")
    t = 0
    for x in liste:
        if not sayi_mi(x):
            raise BasitHata("toplam() sadece sayı listesiyle çalışır", kod="BAS404")
        t += x
    return t


# ---- metinler ----
@KAYIT.islev("birlestir", "Listedeki değerleri verilen ayırıcıyla birleştirip metin yapar")
def _birlestir(liste, ayirac=""):
    if not isinstance(liste, list):
        raise BasitHata("birlestir() ilk değer olarak liste ister", kod="BAS404")
    return goster(ayirac).join(goster(x) for x in liste)


@KAYIT.islev("bol", "Metni ayırıcıya göre parçalara böler. Ayırıcı boşsa harflere böler")
def _bol(metin, ayirac=" "):
    _metin_mi(metin, "bol")
    _metin_mi(ayirac, "bol")
    if ayirac == "":
        return list(metin)
    return metin.split(ayirac)


@KAYIT.islev("degistir", "Metinde bir parçayı başka bir parçayla değiştirir")
def _degistir(metin, eski, yeni):
    _metin_mi(metin, "degistir")
    _metin_mi(eski, "degistir")
    _metin_mi(yeni, "degistir")
    return metin.replace(eski, yeni)


@KAYIT.islev("kirp", "Metnin başındaki ve sonundaki boşlukları siler")
def _kirp(metin):
    _metin_mi(metin, "kirp")
    return metin.strip()


@KAYIT.islev("baslar_mi", "Metin verilen parçayla başlıyor mu?")
def _baslar_mi(metin, on):
    _metin_mi(metin, "baslar_mi")
    _metin_mi(on, "baslar_mi")
    return metin.startswith(on)


@KAYIT.islev("biter_mi", "Metin verilen parçayla bitiyor mu?")
def _biter_mi(metin, son):
    _metin_mi(metin, "biter_mi")
    _metin_mi(son, "biter_mi")
    return metin.endswith(son)


@KAYIT.islev("bul", "Metinde parçanın konumunu verir, bulunamazsa -1")
def _bul(metin, alt):
    _metin_mi(metin, "bul")
    _metin_mi(alt, "bul")
    return metin.find(alt)


@KAYIT.islev("buyuk_harf", "Metni büyük harfe çevirir (Türkçe i/ı kuralına uyar)")
def _buyuk(s):
    _metin_mi(s, "buyuk_harf")
    return s.replace("i", "İ").replace("ı", "I").upper()


@KAYIT.islev("kucuk_harf", "Metni küçük harfe çevirir (Türkçe I/İ kuralına uyar)")
def _kucuk(s):
    _metin_mi(s, "kucuk_harf")
    return s.replace("I", "ı").replace("İ", "i").lower()


# ---- yardım ----
@KAYIT.islev("yardim", "Bir işlevin ya da eklentinin ne yaptığını gösterir. Adsız çağrılırsa listeyi verir")
def _yardim(ad=None):
    if ad is None:
        from basit.yardim import yardim_yazdir
        yardim_yazdir()
        return
    from basit.yardim import yardim_metni
    metin = yardim_metni(ad)
    if metin is not None:
        print(metin)
        return
    if ad in YERLESIK:
        k = YERLESIK[ad]
        print(f"{ad}: {k.aciklama}")
        for isim in sorted(k.belgeler):
            print(f"  {isim} - {k.belgeler[isim]}")
        return
    if ad in KAYIT.belgeler:
        print(f"{ad} - {KAYIT.belgeler[ad]}")
        return
    for eklenti_ad, kayit in YERLESIK.items():
        if ad in kayit.belgeler:
            print(f"{ad} ({eklenti_ad}) - {kayit.belgeler[ad]}")
            return
    print(f"'{ad}' adında bir işlev ya da eklenti yok. Liste için yardim() yaz.")


# Liste yardımcılarının Basit adları ve yardım metinleri.
from basit import degerler as _degerler
from basit.koleksiyon import KAYIT as _KOLEKSIYON

for _ad, _f in _KOLEKSIYON.islevler.items():
    KAYIT.islev(_ad, _KOLEKSIYON.belgeler[_ad])(_f)

for _ad in (
    "liste_boyu", "liste_en_buyuk", "liste_en_kucuk", "liste_toplam",
    "liste_ortalama", "liste_carpim", "liste_sirali_mi", "liste_terstir",
    "liste_basla", "liste_bitir", "liste_iceriyor_mi", "liste_index",
    "liste_birlestir", "liste_kes", "liste_ayir", "liste_duplikat_sil",
    "liste_uzat", "liste_sirala",
):
    _f = getattr(_degerler, _ad)
    # Kayıt dekoratörü işlevin adını da saklar.
    KAYIT.islev(_ad, _f.__doc__)(_f)


@KAYIT.islev("liste_map", "Listedeki her elemana işlevi uygular")
def _liste_map(liste, f):
    return _donustur(liste, f)


@KAYIT.islev("liste_filtrele", "İşlevin doğru bulduğu liste elemanlarını seçer")
def _liste_filtrele(liste, f):
    return _suz(liste, f)


@KAYIT.islev("liste_her_icinde", "Her eleman için indis, eleman ve işlev sonucunu verir")
def _liste_her_icinde(liste, f):
    if not isinstance(liste, list):
        raise BasitHata("liste_her_icinde() liste ister", kod="BAS404")
    y = aktif_yorumlayici()
    return [[i, x, y.cagir(f, [x])] for i, x in enumerate(liste)]


@KAYIT.islev("liste_max_min", "Listenin en büyük ve en küçük elemanını verir")
def _liste_max_min(liste):
    if not isinstance(liste, list) or not liste:
        raise BasitHata("liste_max_min() boş olmayan liste ister", kod="BAS404")
    return [_enbuyuk(liste), _enkucuk(liste)]
