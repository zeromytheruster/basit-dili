"""Değer türleri, gösterim ve işleçler."""

from basit.hata import BasitHata


class Islev:
    def __init__(self, ad, params, govde, ortam):
        self.ad, self.params, self.govde, self.ortam = ad, params, govde, ortam


def sayi_mi(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def tur_adi(v):
    if v is None:
        return "bos"
    if isinstance(v, bool):
        return "mantik"
    if sayi_mi(v):
        return "sayi"
    if isinstance(v, str):
        return "metin"
    if isinstance(v, list):
        return "liste"
    if isinstance(v, dict):
        return "sozluk"
    return "islev"


def goster(v, tirnak=False):
    if v is None:
        return "bos"
    if v is True:
        return "dogru"
    if v is False:
        return "yanlis"
    if isinstance(v, float):
        if v.is_integer() and abs(v) < 1e15:
            return str(int(v))
        return format(v, ".12g")
    if isinstance(v, str):
        return f"'{v}'" if tirnak else v
    if isinstance(v, list):
        return "[" + ", ".join(goster(x, True) for x in v) + "]"
    if isinstance(v, dict):
        return "{" + ", ".join(f"{goster(k, True)}: {goster(x, True)}" for k, x in v.items()) + "}"
    if isinstance(v, Islev):
        return f"<islev {v.ad}>"
    if callable(v):
        return f"<yerlesik {getattr(v, 'basit_ad', '?')}>"
    return str(v)


def esit(a, b):
    return _esit(a, b, set())


def _esit(a, b, gorulen):
    if isinstance(a, bool) != isinstance(b, bool):
        return False
    if isinstance(a, list) or isinstance(b, list):
        if not isinstance(a, list) or not isinstance(b, list) or len(a) != len(b):
            return False
        cift = (id(a), id(b))
        if cift in gorulen:
            return True
        gorulen.add(cift)
        return all(_esit(x, y, gorulen) for x, y in zip(a, b))
    if isinstance(a, dict) or isinstance(b, dict):
        if not isinstance(a, dict) or not isinstance(b, dict) or len(a) != len(b):
            return False
        cift = (id(a), id(b))
        if cift in gorulen:
            return True
        gorulen.add(cift)
        eslesmeyen = list(b.items())
        for anahtar, deger in a.items():
            for i, (diger_anahtar, diger_deger) in enumerate(eslesmeyen):
                if _esit(anahtar, diger_anahtar, gorulen):
                    if not _esit(deger, diger_deger, gorulen):
                        return False
                    del eslesmeyen[i]
                    break
            else:
                return False
        return True
    return a == b


def anahtar_kontrol(k):
    if not isinstance(k, (str, int, float, bool)):
        raise BasitHata("Sözlük anahtarı metin, sayı veya mantık değeri olmalı")
    return k


def ikili_islem(op, a, b):
    hata = BasitHata(f"'{op}' işlemi {tur_adi(a)} ve {tur_adi(b)} için geçersiz")
    if op == "+":
        if sayi_mi(a) and sayi_mi(b):
            return a + b
        if isinstance(a, str) or isinstance(b, str):
            return goster(a) + goster(b)
        if isinstance(a, list) and isinstance(b, list):
            return a + b
        raise hata
    if op == "==":
        return esit(a, b)
    if op == "!=":
        return not esit(a, b)
    if op in ("<", ">", "<=", ">="):
        if (sayi_mi(a) and sayi_mi(b)) or (isinstance(a, str) and isinstance(b, str)):
            return {"<": a < b, ">": a > b, "<=": a <= b, ">=": a >= b}[op]
        raise hata
    if op == "*":
        if sayi_mi(a) and sayi_mi(b):
            return a * b
        if isinstance(a, (str, list)) and isinstance(b, int) and not isinstance(b, bool):
            return a * b
        raise hata
    if not (sayi_mi(a) and sayi_mi(b)):
        raise hata
    if op == "-":
        return a - b
    if op == "/":
        if b == 0:
            raise BasitHata("Sıfıra bölme hatası")
        if isinstance(a, int) and isinstance(b, int) and a % b == 0:
            return a // b
        return a / b
    if op == "//":
        if b == 0:
            raise BasitHata("Sıfıra bölme hatası")
        return a // b
    if op == "%":
        if b == 0:
            raise BasitHata("Sıfıra bölme hatası")
        return a % b
    if op == "**":
        try:
            r = a ** b
        except OverflowError:
            raise BasitHata("Sayı çok büyük")
        except ZeroDivisionError:
            raise BasitHata("Sıfıra bölme hatası")
        if isinstance(r, complex):
            raise BasitHata("Negatif sayının kesirli üssü alınamaz")
        return r
    raise hata


def indeks_duzelt(nesne, idx):
    if isinstance(idx, float) and idx.is_integer():
        idx = int(idx)
    if not isinstance(idx, int) or isinstance(idx, bool):
        raise BasitHata("İndeks bir tam sayı olmalı")
    n = len(nesne)
    k = idx + n if idx < 0 else idx
    if not 0 <= k < n:
        raise BasitHata(f"İndeks sınır dışında (uzunluk {n}, istenen {idx})")
    return k


# ==================== LİSTE İŞLEME İYİLEŞTİRMELERİ ====================

def liste_boyu(lst):
    """Listenin uzunluğunu döndürür."""
    if not isinstance(lst, list):
        raise BasitHata("liste_boyu() bir liste ister")
    return len(lst)


def liste_en_buyuk(lst):
    """Listedeki en büyük elemanı döndürür."""
    if not isinstance(lst, list) or len(lst) == 0:
        raise BasitHata("liste_en_buyuk() boş olmayan bir liste ister")
    return max(lst)


def liste_en_kucuk(lst):
    """Listedeki en küçük elemanı döndürür."""
    if not isinstance(lst, list) or len(lst) == 0:
        raise BasitHata("liste_en_kucuk() boş olmayan bir liste ister")
    return min(lst)


def liste_toplam(lst):
    """Listedeki tüm sayıların toplamını döndürür."""
    if not isinstance(lst, list):
        raise BasitHata("liste_toplam() bir liste ister")
    toplam = 0
    for x in lst:
        if sayi_mi(x):
            toplam += x
        else:
            raise BasitHata(f"liste_toplam() sadece sayı içeren liste alır, '{x}' geçersiz")
    return toplam


def liste_ortalama(lst):
    """Listedeki tüm sayıların ortalamasını döndürür."""
    if not isinstance(lst, list) or len(lst) == 0:
        raise BasitHata("liste_ortalama() boş olmayan bir liste ister")
    return liste_toplam(lst) / liste_boyu(lst)


def liste_carpim(lst):
    """Listedeki tüm sayıların çarpımını döndürür."""
    if not isinstance(lst, list):
        raise BasitHata("liste_carpim() bir liste ister")
    carpim = 1
    for x in lst:
        if sayi_mi(x):
            carpim *= x
        else:
            raise BasitHata(f"liste_carpim() sadece sayı içeren liste alır, '{x}' geçersiz")
    return carpim


def liste_max_min(lst):
    """Listedeki en büyük ve en küçük elemanları döndürür (tuple)."""
    if not isinstance(lst, list) or len(lst) == 0:
        raise BasitHata("liste_max_min() boş olmayan bir liste ister")
    return (max(lst), min(lst))


def liste_sirali_mi(lst):
    """Listenin sıralı olup olmadığını döndürür."""
    if not isinstance(lst, list):
        raise BasitHata("liste_sirali_mi() bir liste ister", kod="BAS404")
    if len(lst) <= 1:
        return True
    for i in range(len(lst) - 1):
        if lst[i] > lst[i + 1]:
            return False
    return True


def liste_terstir(lst):
    """Listeyi tersine döndürür (yeni liste döner)."""
    if not isinstance(lst, list):
        raise BasitHata("liste_terstir() bir liste ister")
    return lst[::-1]


def liste_basla(lst, sayi):
    """Listenin ilk 'sayi' elemanını döndürür."""
    if not isinstance(lst, list):
        raise BasitHata("liste_basla() bir liste ister", kod="BAS404")
    if not isinstance(sayi, int) or isinstance(sayi, bool) or sayi < 0:
        raise BasitHata("liste_basla() negatif olmayan tam sayı ister", kod="BAS404")
    return lst[:sayi]


def liste_bitir(lst, sayi):
    """Listenin son 'sayi' elemanını döndürür."""
    if not isinstance(lst, list):
        raise BasitHata("liste_bitir() bir liste ister", kod="BAS404")
    if not isinstance(sayi, int) or isinstance(sayi, bool) or sayi < 0:
        raise BasitHata("liste_bitir() negatif olmayan tam sayı ister", kod="BAS404")
    return lst[-sayi:] if sayi else []


def liste_iceriyor_mi(lst, aranan):
    """Listede 'aranan' eleman var mı döndürür."""
    if not isinstance(lst, list):
        raise BasitHata("liste_iceriyor_mi() bir liste ister")
    return aranan in lst


def liste_index(lst, aranan):
    """Listede 'aranan' elemanın indeksini döndürür (bulunamazsa -1)."""
    if not isinstance(lst, list):
        raise BasitHata("liste_index() bir liste ister")
    try:
        return lst.index(aranan)
    except ValueError:
        return -1


def liste_filtrele(lst, sart):
    """Listeyi bir şart (işlev veya lambda benzeri) ile filtreler."""
    if not isinstance(lst, list):
        raise BasitHata("liste_filtrele() bir liste ister")
    sonuc = []
    for x in lst:
        try:
            if sart(x):
                sonuc.append(x)
        except Exception as e:
            raise BasitHata(f"liste_filtrele() şartı '{x}' için hata verdi: {e}")
    return sonuc


def liste_map(lst, islev):
    """Listedeki her elemanı bir işlev ile dönüştürür."""
    if not isinstance(lst, list):
        raise BasitHata("liste_map() bir liste ister")
    sonuc = []
    for x in lst:
        try:
            sonuc.append(islev(x))
        except Exception as e:
            raise BasitHata(f"liste_map() işlevi '{x}' için hata verdi: {e}")
    return sonuc


def liste_her_icinde(lst, islev):
    """Listedeki her eleman için bir işlev uygular ve sonuçları döndürür."""
    if not isinstance(lst, list):
        raise BasitHata("liste_her_icinde() bir liste ister")
    sonuc = []
    for i, x in enumerate(lst):
        try:
            sonuc.append((i, x, islev(x)))
        except Exception as e:
            raise BasitHata(f"liste_her_icinde() '{x}' için hata verdi: {e}")
    return sonuc


def liste_birlestir(lst1, lst2):
    """İki listeyi birleştirir."""
    if not isinstance(lst1, list) or not isinstance(lst2, list):
        raise BasitHata("liste_birlestir() iki liste ister")
    return lst1 + lst2


def liste_kes(lst, baslangic, bitis=None):
    """Listeyi bir aralığı keser (slice benzeri)."""
    if not isinstance(lst, list):
        raise BasitHata("liste_kes() bir liste ister")
    if any(v is not None and (not isinstance(v, int) or isinstance(v, bool))
           for v in (baslangic, bitis)):
        raise BasitHata("liste_kes() tam sayı sınırları ister", kod="BAS404")
    if bitis is None:
        return lst[baslangic:]
    return lst[baslangic:bitis]


def liste_ayir(lst, aranan):
    """Listeden 'aranan' elemanları çıkarır."""
    if not isinstance(lst, list):
        raise BasitHata("liste_ayir() bir liste ister")
    return [x for x in lst if x != aranan]


def liste_duplikat_sil(lst):
    """Listedeki duplikat elemanları siler (sıralamayı korur)."""
    if not isinstance(lst, list):
        raise BasitHata("liste_duplikat_sil() bir liste ister")
    gorulen = set()
    sonuc = []
    for x in lst:
        try:
            if x not in gorulen:
                gorulen.add(x)
                sonuc.append(x)
        except TypeError:
            # Hash edilemeyen tipler için liste kullan
            if x not in sonuc:
                sonuc.append(x)
    return sonuc


def liste_uzat(lst, sayi):
    """Listeyi 'sayi' kadar uzatır (None ile)."""
    if not isinstance(lst, list):
        raise BasitHata("liste_uzat() bir liste ister")
    if not isinstance(sayi, int) or isinstance(sayi, bool) or sayi < 0:
        raise BasitHata("liste_uzat() negatif olmayan tam sayı ister", kod="BAS404")
    return lst + [None] * sayi


def liste_sirala(lst, terstir=False):
    """Listeyi sıralar (terstir=True ise azalan)."""
    if not isinstance(lst, list):
        raise BasitHata("liste_sirala() bir liste ister")
    try:
        return sorted(lst, reverse=terstir)
    except TypeError:
        raise BasitHata("liste_sirala() sadece sayı veya metin içeren liste alır")
