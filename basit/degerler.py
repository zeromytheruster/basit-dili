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
