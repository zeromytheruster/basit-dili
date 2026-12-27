"""Lexer: kaynak kodu token listesine çevirir."""

from basit.hata import BasitHata

ANAHTAR = {
    "eger", "degilse", "iken", "her", "icinde", "tekrar", "kez",
    "islev", "dondur", "dur", "devam", "bitti",
    "ve", "veya", "degil", "dogru", "yanlis", "bos", "eklenti", "ice_aktar",
    "dene", "yakala",
}
# Türkçe karakterli yazımlar da kabul edilir
ALIAS = {
    "eğer": "eger", "değilse": "degilse", "içinde": "icinde",
    "işlev": "islev", "döndür": "dondur", "değil": "degil",
    "doğru": "dogru", "boş": "bos", "içe_aktar": "ice_aktar",
}
OPS2 = ("==", "!=", "<=", ">=", "**", "//", "+=", "-=", "*=", "/=", "->")
OPS1 = "+-*/%<>=()[]{},:"
RAKAM = "0123456789"


class Tok:
    __slots__ = ("t", "v", "satir", "satirler")

    def __init__(self, t, v, satir, satirler=None):
        self.t, self.v, self.satir, self.satirler = t, v, satir, satirler


def lexer(kaynak, satir0=1):
    toks = []
    i, n = 0, len(kaynak)
    satir = satir0
    derinlik = 0  # ( ) [ ] { } içinde satır sonları yok sayılır

    def tok_ekle(t, v, satir_no=None, satirler=None):
        toks.append(Tok(t, v, satir if satir_no is None else satir_no, satirler))

    while i < n:
        c = kaynak[i]
        if c in " \t\r":
            i += 1
            continue
        if c == "#":
            while i < n and kaynak[i] != "\n":
                i += 1
            continue
        if c == "\n":
            if derinlik == 0 and toks and toks[-1].t != "SATIR":
                tok_ekle("SATIR", "\n")
            satir += 1
            i += 1
            continue
        if c in RAKAM:
            j = i
            while j < n and kaynak[j] in RAKAM:
                j += 1
            if j + 1 < n and kaynak[j] == "." and kaynak[j + 1] in RAKAM:
                j += 1
                while j < n and kaynak[j] in RAKAM:
                    j += 1
                tok_ekle("SAYI", float(kaynak[i:j]))
            else:
                tok_ekle("SAYI", int(kaynak[i:j]))
            i = j
            continue
        if c in "\"'":
            if kaynak[i:i + 3] == c * 3:
                uclu = c * 3
                acilis = satir
                j = i + 3
                tampon = []
                metin_satirlari = []

                def ekle(deger, kaynak_satiri):
                    tampon.append(deger)
                    metin_satirlari.extend([kaynak_satiri] * len(deger))

                while True:
                    if j >= n:
                        raise BasitHata("Metin kapatılmadı", acilis)
                    if kaynak[j:j + 3] == uclu:
                        break
                    ch = kaynak[j]
                    if ch == "\n":
                        ekle("\n", satir)
                        satir += 1
                        j += 1
                        continue
                    if ch == "\\" and j + 1 < n:
                        e = kaynak[j + 1]
                        ekle({"n": "\n", "r": "\r", "t": "\t", "\\": "\\",
                              "{": "\x01", "}": "}",
                              '"': '"', "'": "'"}.get(e, "\\" + e), satir)
                        j += 2
                        continue
                    ekle(ch, satir)
                    j += 1
                tok_ekle("METIN", "".join(tampon), acilis, metin_satirlari)
                i = j + 3
                continue
            tirnak = c
            j = i + 1
            tampon = []
            while True:
                if j >= n or kaynak[j] == "\n":
                    raise BasitHata("Metin kapatılmadı", satir)
                ch = kaynak[j]
                if ch == tirnak:
                    break
                if ch == "\\" and j + 1 < n:
                    e = kaynak[j + 1]
                    tampon.append({"n": "\n", "r": "\r", "t": "\t", "\\": "\\",
                                   "{": "\x01", "}": "}",
                                   '"': '"', "'": "'"}.get(e, "\\" + e))
                    j += 2
                    continue
                tampon.append(ch)
                j += 1
            tok_ekle("METIN", "".join(tampon))
            i = j + 1
            continue
        if c.isalpha() or c == "_":
            j = i
            while j < n and (kaynak[j].isalnum() or kaynak[j] == "_"):
                j += 1
            kelime = ALIAS.get(kaynak[i:j], kaynak[i:j])
            tok_ekle("ANAHTAR" if kelime in ANAHTAR else "AD", kelime)
            i = j
            continue
        if kaynak[i:i + 2] in OPS2:
            tok_ekle("OP", kaynak[i:i + 2])
            i += 2
            continue
        if c in OPS1:
            if c in "([{":
                derinlik += 1
            elif c in ")]}":
                derinlik = max(0, derinlik - 1)
            tok_ekle("OP", c)
            i += 1
            continue
        raise BasitHata(f"Tanınmayan karakter '{c}'", satir)

    if toks and toks[-1].t != "SATIR":
        tok_ekle("SATIR", "\n")
    tok_ekle("SON", "dosya sonu")
    return toks
