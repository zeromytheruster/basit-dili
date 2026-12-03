"""Parser: token listesinden soyut sözdizim ağacı (AST) kurar."""

from basit.hata import BasitHata
from basit.lexer import lexer


def _ifade_sonu_bul(s, bas, satir):
    """'{' sonrası eşleşen '}' konumunu bulur; iç içe {...} ve tırnakları dikkate alır."""
    derinlik = 1
    i = bas
    n = len(s)
    tirnak = None
    while i < n:
        c = s[i]
        if tirnak:
            if c == "\\" and i + 1 < n:
                i += 2
                continue
            if c == tirnak:
                tirnak = None
        else:
            if c in ("'", '"'):
                tirnak = c
            elif c == "{":
                derinlik += 1
            elif c == "}":
                derinlik -= 1
                if derinlik == 0:
                    return i
        i += 1
    raise BasitHata("Metin içindeki '{' kapatılmadı", satir, kod="BAS105")


def metin_dugumu(s, satir, satirler=None):
    """'Merhaba {isim}' gibi metinleri parçalara ayırır."""
    if "{" not in s:
        return ("sabit", s.replace("\x01", "{"))
    dugumler = []
    i = 0
    n = len(s)
    tampon = []
    while i < n:
        c = s[i]
        if c == "{":
            ifade_satiri = satirler[i] if satirler else satir
            if tampon:
                dugumler.append(("sabit", "".join(tampon).replace("\x01", "{")))
                tampon.clear()
            son = _ifade_sonu_bul(s, i + 1, ifade_satiri)
            p = s[i + 1:son]
            a = Ayristirici(lexer(p, ifade_satiri))
            e = a.ifade()
            if a.bak().t not in ("SATIR", "SON"):
                raise BasitHata(f"Metin içindeki {{{p}}} ifadesi geçersiz", ifade_satiri, kod="BAS103")
            dugumler.append(("metinyap", e))
            i = son + 1
        else:
            tampon.append(c)
            i += 1
    if tampon:
        dugumler.append(("sabit", "".join(tampon).replace("\x01", "{")))
    return ("birlestir", dugumler)


BLOK_SONLARI = ("bitti", "degilse", "yakala")


class Ayristirici:
    def __init__(self, toks):
        self.t = toks
        self.i = 0

    # -- yardımcılar --
    def bak(self):
        return self.t[self.i]

    def ilerle(self):
        tk = self.t[self.i]
        self.i += 1
        return tk

    def op(self, *ops):
        tk = self.bak()
        return tk.t == "OP" and tk.v in ops

    def anahtar(self, *ks):
        tk = self.bak()
        return tk.t == "ANAHTAR" and tk.v in ks

    @staticmethod
    def ad(tk):
        if tk.t == "SATIR":
            return "satır sonu"
        if tk.t == "SON":
            return "dosya sonu"
        return f"'{tk.v}'"

    def bekle_op(self, o):
        tk = self.bak()
        if tk.t == "OP" and tk.v == o:
            return self.ilerle()
        raise BasitHata(f"'{o}' bekleniyordu ama {self.ad(tk)} bulundu", tk.satir)

    def bekle_anahtar(self, k):
        tk = self.bak()
        if tk.t == "ANAHTAR" and tk.v == k:
            return self.ilerle()
        raise BasitHata(f"'{k}' bekleniyordu ama {self.ad(tk)} bulundu", tk.satir)

    def satir_sonu(self):
        tk = self.bak()
        if tk.t == "SATIR":
            self.ilerle()
        elif tk.t != "SON":
            raise BasitHata(f"Satır sonu bekleniyordu ama {self.ad(tk)} bulundu", tk.satir)

    # -- program ve bloklar --
    def program(self):
        s = []
        while True:
            tk = self.bak()
            if tk.t == "SATIR":
                self.ilerle()
                continue
            if tk.t == "SON":
                return s
            s.append(self.stmt())

    def blok(self, acilis_satiri):
        s = []
        while True:
            tk = self.bak()
            if tk.t == "SATIR":
                self.ilerle()
                continue
            if tk.t == "SON":
                raise BasitHata("Bu blok 'bitti' ile kapatılmadı", acilis_satiri)
            if tk.t == "ANAHTAR" and tk.v in BLOK_SONLARI:
                return s
            s.append(self.stmt())

    # -- deyimler --
    def stmt(self):
        tk = self.bak()
        if tk.t == "ANAHTAR":
            v = tk.v
            if v == "eger":
                return self.eger()
            if v == "iken":
                sat = self.ilerle().satir
                kosul = self.ifade()
                self.satir_sonu()
                govde = self.blok(sat)
                self.bekle_anahtar("bitti")
                self.satir_sonu()
                return ("iken", sat, kosul, govde)
            if v == "her":
                sat = self.ilerle().satir
                ad = self.ilerle()
                if ad.t != "AD":
                    raise BasitHata("'her' den sonra bir değişken adı gelmeli", sat)
                self.bekle_anahtar("icinde")
                kaynak = self.ifade()
                self.satir_sonu()
                govde = self.blok(sat)
                self.bekle_anahtar("bitti")
                self.satir_sonu()
                return ("her", sat, ad.v, kaynak, govde)
            if v == "tekrar":
                sat = self.ilerle().satir
                sayi = self.ifade()
                self.bekle_anahtar("kez")
                self.satir_sonu()
                govde = self.blok(sat)
                self.bekle_anahtar("bitti")
                self.satir_sonu()
                return ("tekrar", sat, sayi, govde)
            if v == "dene":
                sat = self.ilerle().satir
                self.satir_sonu()
                govde = self.blok(sat)
                self.bekle_anahtar("yakala")
                ad = self.ilerle()
                if ad.t != "AD":
                    raise BasitHata("'yakala' dan sonra hata mesajının adı gelmeli", ad.satir)
                self.satir_sonu()
                yakala = self.blok(sat)
                self.bekle_anahtar("bitti")
                self.satir_sonu()
                return ("dene", sat, govde, ad.v, yakala)
            if v == "islev":
                sat = self.ilerle().satir
                ad = self.ilerle()
                if ad.t != "AD":
                    raise BasitHata("'islev' den sonra işlev adı gelmeli", sat)
                self.bekle_op("(")
                params = self._parametre_listesi()
                self.bekle_op(")")
                self.satir_sonu()
                govde = self.blok(sat)
                self.bekle_anahtar("bitti")
                self.satir_sonu()
                return ("islev", sat, ad.v, params, govde)
            if v == "dondur":
                sat = self.ilerle().satir
                deger = None
                if self.bak().t not in ("SATIR", "SON"):
                    deger = self.ifade()
                self.satir_sonu()
                return ("dondur", sat, deger)
            if v in ("dur", "devam"):
                sat = self.ilerle().satir
                self.satir_sonu()
                return (v, sat)
            if v == "eklenti":
                sat = self.ilerle().satir
                ad = self.ilerle()
                if ad.t != "AD":
                    raise BasitHata("'eklenti' den sonra eklenti adı gelmeli", sat)
                self.satir_sonu()
                return ("eklenti", sat, ad.v)
            if v == "ice_aktar":
                sat = self.ilerle().satir
                yol = self.ifade()
                self.satir_sonu()
                return ("ice_aktar", sat, yol)
            if v in BLOK_SONLARI:
                raise BasitHata(f"Beklenmedik '{v}' (açık bir blok yok)", tk.satir)

        sat = tk.satir
        e = self.ifade()
        if self.op("=", "+=", "-=", "*=", "/="):
            o = self.ilerle().v
            if e[0] not in ("ad", "indeks"):
                raise BasitHata("Atama hedefi geçersiz", sat)
            deger = self.ifade()
            if o != "=":
                deger = ("ikili", o[0], e, deger)
            self.satir_sonu()
            return ("ata", sat, e, deger)
        self.satir_sonu()
        return ("ifade", sat, e)

    def eger(self):
        sat = self.ilerle().satir
        kosul = self.ifade()
        self.satir_sonu()
        govde = self.blok(sat)
        degilse = []
        if self.anahtar("degilse"):
            self.ilerle()
            if self.anahtar("eger"):          # degilse eger ... zinciri
                degilse = [self.eger()]       # iç 'eger' kendi 'bitti'sini tüketir
                return ("eger", sat, kosul, govde, degilse)
            self.satir_sonu()
            degilse = self.blok(sat)
        self.bekle_anahtar("bitti")
        self.satir_sonu()
        return ("eger", sat, kosul, govde, degilse)

    # -- ifadeler (öncelik: veya < ve < degil < karşılaştırma < +- < */%// < birli- < **) --
    def ifade(self):
        sol = self.ve()
        while self.anahtar("veya"):
            self.ilerle()
            sol = ("mantik", "veya", sol, self.ve())
        return sol

    def ve(self):
        sol = self.degil()
        while self.anahtar("ve"):
            self.ilerle()
            sol = ("mantik", "ve", sol, self.degil())
        return sol

    def degil(self):
        if self.anahtar("degil"):
            self.ilerle()
            return ("degil", self.degil())
        return self.karsilastir()

    def karsilastir(self):
        sol = self.toplam()
        while self.op("==", "!=", "<", ">", "<=", ">="):
            o = self.ilerle().v
            sol = ("ikili", o, sol, self.toplam())
        return sol

    def toplam(self):
        sol = self.carpim()
        while self.op("+", "-"):
            o = self.ilerle().v
            sol = ("ikili", o, sol, self.carpim())
        return sol

    def carpim(self):
        sol = self.birli()
        while self.op("*", "/", "%", "//"):
            o = self.ilerle().v
            sol = ("ikili", o, sol, self.birli())
        return sol

    def birli(self):
        if self.op("-"):
            self.ilerle()
            return ("eksi", self.birli())
        if self.op("+"):
            self.ilerle()
            return ("arti", self.birli())
        return self.us()

    def us(self):
        taban = self.sonek()
        if self.op("**"):
            self.ilerle()
            return ("ikili", "**", taban, self.birli())
        return taban

    def liste_oku(self, kapat):
        a = []
        while not self.op(kapat):
            a.append(self.ifade())
            if self.op(","):
                self.ilerle()
            else:
                break
        self.bekle_op(kapat)
        return a

    def sozluk_oku(self):
        ciftler = []
        while not self.op("}"):
            k = self.ifade()
            self.bekle_op(":")
            v = self.ifade()
            ciftler.append((k, v))
            if self.op(","):
                self.ilerle()
            else:
                break
        self.bekle_op("}")
        return ("sozluk", ciftler)

    def _parametre_listesi(self):
        params = []
        varsayilan_goruldu = False
        if not self.op(")"):
            while True:
                p = self.ilerle()
                if p.t != "AD":
                    raise BasitHata("Parametre adı bekleniyordu", p.satir)
                varsayilan = None
                if self.op("="):
                    self.ilerle()
                    varsayilan = self.ifade()
                    varsayilan_goruldu = True
                elif varsayilan_goruldu:
                    raise BasitHata("Varsayılan değerli parametreden sonra normal parametre gelemez", p.satir, kod="BAS103")
                params.append((p.v, varsayilan))
                if self.op(","):
                    self.ilerle()
                else:
                    break
        return params

    def sonek(self):
        e = self.asal()
        while True:
            if self.op("("):
                self.ilerle()
                e = ("cagri", e, self.liste_oku(")"))
            elif self.op("["):
                self.ilerle()
                if self.op(":"):
                    self.ilerle()
                    son = None if self.op("]") else self.ifade()
                    self.bekle_op("]")
                    e = ("dilim", e, None, son)
                else:
                    idx = self.ifade()
                    if self.op(":"):
                        self.ilerle()
                        son = None if self.op("]") else self.ifade()
                        self.bekle_op("]")
                        e = ("dilim", e, idx, son)
                    else:
                        self.bekle_op("]")
                        e = ("indeks", e, idx)
            else:
                return e

    def asal(self):
        tk = self.ilerle()
        if tk.t == "SAYI":
            return ("sabit", tk.v)
        if tk.t == "METIN":
            return metin_dugumu(tk.v, tk.satir, tk.satirler)
        if tk.t == "AD":
            return ("ad", tk.v)
        if tk.t == "ANAHTAR":
            if tk.v == "dogru":
                return ("sabit", True)
            if tk.v == "yanlis":
                return ("sabit", False)
            if tk.v == "bos":
                return ("sabit", None)
            if tk.v == "islev":
                self.bekle_op("(")
                params = self._parametre_listesi()
                self.bekle_op(")")
                self.bekle_op("->")
                ifade_ast = self.ifade()
                return ("islev_ifade", tk.satir, params, [("dondur", tk.satir, ifade_ast)])
        if tk.t == "OP":
            if tk.v == "(":
                e = self.ifade()
                self.bekle_op(")")
                return e
            if tk.v == "[":
                return ("liste", self.liste_oku("]"))
            if tk.v == "{":
                return self.sozluk_oku()
        raise BasitHata(f"Beklenmedik {self.ad(tk)}", tk.satir)
