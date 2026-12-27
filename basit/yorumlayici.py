"""Yorumlayıcı: AST'yi çalıştırır."""

import os

from basit.hata import BasitHata
from basit.lexer import lexer
from basit.ayristirici import Ayristirici
from basit.degerler import Islev, anahtar_kontrol, goster, ikili_islem, indeks_duzelt, sayi_mi, tur_adi
from basit.cekirdek import KAYIT as CEKIRDEK_KAYIT
from basit.eklenti import AKTIF, _AKTIF_YORUMLAYICI, eklenti_bul

class Dur(Exception):
    pass


class Devam(Exception):
    pass


class Dondur(Exception):
    def __init__(self, deger):
        self.deger = deger


class Ortam:
    def __init__(self, ust=None):
        self.d = {}
        self.ust = ust

    def bul(self, ad):
        o = self
        while o is not None:
            if ad in o.d:
                return o.d[ad]
            o = o.ust
        raise BasitHata(f"'{ad}' tanımlı değil (yazım hatası mı? eklenti mi eklenmedi?)")

    def icerir(self, ad):
        """Bu ortamda veya üst kapsamlarda adın tanımlı olup olmadığını söyler."""
        o = self
        while o is not None:
            if ad in o.d:
                return True
            o = o.ust
        return False

    def ata(self, ad, deger):
        o = self
        while o is not None:
            if ad in o.d:
                o.d[ad] = deger
                return
            o = o.ust
        self.d[ad] = deger

    def tanimla(self, ad, deger):
        self.d[ad] = deger


class Yorumlayici:
    def __init__(self, kok=None):
        self.kok = kok  # proje klasörü: eklentiler/ burada aranır
        self.genel = Ortam()
        for ad, f in CEKIRDEK_KAYIT.islevler.items():
            self.genel.tanimla(ad, f)
        self.dongu = 0
        self.islevde = False
        self.ice_aktarilanlar = set()
        AKTIF[0] = self

    def calistir(self, program):
        tok = _AKTIF_YORUMLAYICI.set(self)
        try:
            self.blok(program, self.genel)
        finally:
            _AKTIF_YORUMLAYICI.reset(tok)

    def blok(self, stmts, ortam):
        for s in stmts:
            self.stmt(s, ortam)

    def stmt(self, s, ortam):
        try:
            self._stmt(s, ortam)
        except BasitHata as e:
            if e.satir is None:
                e.satir = s[1]
            raise

    def dongu_calistir(self, govde, ortam):
        """Gövdeyi bir kez çalıştırır. 'dur' ise True döndürür."""
        try:
            self.blok(govde, ortam)
        except Dur:
            return True
        except Devam:
            pass
        return False

    def _stmt(self, s, ortam):
        t = s[0]
        if t == "ifade":
            self.hesapla(s[2], ortam)
        elif t == "ata":
            hedef = s[2]
            deger = self.hesapla(s[3], ortam)
            if hedef[0] == "ad":
                ortam.ata(hedef[1], deger)
            else:
                nesne = self.hesapla(hedef[1], ortam)
                idx = self.hesapla(hedef[2], ortam)
                if isinstance(nesne, list):
                    nesne[indeks_duzelt(nesne, idx)] = deger
                elif isinstance(nesne, dict):
                    nesne[anahtar_kontrol(idx)] = deger
                else:
                    raise BasitHata("Sadece liste ve sözlüklerin elemanı değiştirilebilir (metinler değiştirilemez)")
        elif t == "eger":
            if self.hesapla(s[2], ortam):
                self.blok(s[3], ortam)
            else:
                self.blok(s[4], ortam)
        elif t == "iken":
            self.dongu += 1
            try:
                while self.hesapla(s[2], ortam):
                    if self.dongu_calistir(s[3], ortam):
                        break
            finally:
                self.dongu -= 1
        elif t == "her":
            kaynak = self.hesapla(s[3], ortam)
            if not isinstance(kaynak, (list, str, dict)):
                raise BasitHata("'her' sadece liste, metin ve sözlüklerin üzerinde dönebilir")
            self.dongu += 1
            try:
                for oge in list(kaynak):
                    ortam.ata(s[2], oge)
                    if self.dongu_calistir(s[4], ortam):
                        break
            finally:
                self.dongu -= 1
        elif t == "tekrar":
            n = self.hesapla(s[2], ortam)
            if not sayi_mi(n) or int(n) != n:
                raise BasitHata("'tekrar' tam sayı ister")
            self.dongu += 1
            try:
                for _ in range(int(n)):
                    if self.dongu_calistir(s[3], ortam):
                        break
            finally:
                self.dongu -= 1
        elif t == "dene":
            try:
                self.blok(s[2], ortam)
            except BasitHata as e:
                ortam.ata(s[3], e.mesaj)
                self.blok(s[4], ortam)
        elif t == "islev":
            ortam.tanimla(s[2], Islev(s[2], s[3], s[4], ortam))
        elif t == "dondur":
            if not self.islevde:
                raise BasitHata("'dondur' sadece işlev içinde kullanılabilir")
            raise Dondur(None if s[2] is None else self.hesapla(s[2], ortam))
        elif t == "dur":
            if self.dongu == 0:
                raise BasitHata("'dur' sadece döngü içinde kullanılabilir")
            raise Dur()
        elif t == "devam":
            if self.dongu == 0:
                raise BasitHata("'devam' sadece döngü içinde kullanılabilir")
            raise Devam()
        elif t == "eklenti":
            disari_aktarilanlar = eklenti_bul(s[2], self.kok).tumu()
            cakisanlar = [
                ad for ad, deger in disari_aktarilanlar.items()
                if ortam.icerir(ad) and ortam.bul(ad) is not deger
            ]
            if cakisanlar:
                adlar = ", ".join(sorted(cakisanlar))
                raise BasitHata(
                    f"'{s[2]}' eklentisi mevcut adları ezemez: {adlar}", kod="BAS501"
                )
            for ad, v in disari_aktarilanlar.items():
                ortam.tanimla(ad, v)
        elif t == "ice_aktar":
            yol = self.hesapla(s[2], ortam)
            if not isinstance(yol, str) or not yol.strip():
                raise BasitHata("'ice_aktar' dosya yolu olarak metin ister", kod="BAS404")
            taban = self.kok or os.getcwd()
            tam_yol = yol if os.path.isabs(yol) else os.path.join(taban, yol)
            if not os.path.isfile(tam_yol) and not tam_yol.endswith(".basit"):
                tam_yol += ".basit"
            tam_yol = os.path.abspath(tam_yol)
            if tam_yol in self.ice_aktarilanlar:
                return
            try:
                with open(tam_yol, encoding="utf-8") as f:
                    kaynak = f.read()
            except OSError as e:
                raise BasitHata(f"'{yol}' dosyası içe aktarılamadı: {e}", kod="BAS501")
            self.ice_aktarilanlar.add(tam_yol)
            eski_kok = self.kok
            self.kok = os.path.dirname(tam_yol)
            try:
                program = Ayristirici(lexer(kaynak)).program()
                self.blok(program, ortam)
            except BaseException as hata:
                # Başarısız yüklemeyi sonraki içe aktarmada yeniden dene.
                self.ice_aktarilanlar.discard(tam_yol)
                if isinstance(hata, BasitHata) and hata.kaynak_yolu is None:
                    hata.kaynak_yolu = tam_yol
                    satirlar = kaynak.splitlines()
                    if hata.satir and 1 <= hata.satir <= len(satirlar):
                        hata.kaynak_satiri = satirlar[hata.satir - 1].strip()
                raise
            finally:
                self.kok = eski_kok
        else:
            raise BasitHata(f"Bilinmeyen deyim: {t}")

    def hesapla(self, n, ortam):
        t = n[0]
        if t == "sabit":
            return n[1]
        if t == "ad":
            return ortam.bul(n[1])
        if t == "birlestir":
            return "".join(self.hesapla(p, ortam) for p in n[1])
        if t == "metinyap":
            return goster(self.hesapla(n[1], ortam))
        if t == "liste":
            return [self.hesapla(x, ortam) for x in n[1]]
        if t == "sozluk":
            return {anahtar_kontrol(self.hesapla(k, ortam)): self.hesapla(v, ortam)
                    for k, v in n[1]}
        if t == "eksi":
            v = self.hesapla(n[1], ortam)
            if not sayi_mi(v):
                raise BasitHata(f"'-' işareti {tur_adi(v)} üzerinde kullanılamaz", kod="BAS401")
            return -v
        if t == "arti":
            v = self.hesapla(n[1], ortam)
            if not sayi_mi(v):
                raise BasitHata(f"'+' işareti {tur_adi(v)} üzerinde kullanılamaz", kod="BAS401")
            return +v
        if t == "degil":
            return not self.hesapla(n[1], ortam)
        if t == "mantik":
            sol = bool(self.hesapla(n[2], ortam))
            if n[1] == "ve":
                return sol and bool(self.hesapla(n[3], ortam))
            return sol or bool(self.hesapla(n[3], ortam))
        if t == "ikili":
            return ikili_islem(n[1], self.hesapla(n[2], ortam), self.hesapla(n[3], ortam))
        if t == "dilim":
            nesne = self.hesapla(n[1], ortam)
            if not isinstance(nesne, (list, str)):
                raise BasitHata(f"{tur_adi(nesne)} değeri dilimlenemez", kod="BAS404")
            bas = None if n[2] is None else self.hesapla(n[2], ortam)
            son = None if n[3] is None else self.hesapla(n[3], ortam)
            for sinir in (bas, son):
                if sinir is not None and (not isinstance(sinir, int) or isinstance(sinir, bool)):
                    raise BasitHata("Dilimleme sınırları tam sayı olmalı", kod="BAS401")
            return nesne[bas:son]
        if t == "islev_ifade":
            return Islev("<isimsiz>", n[2], n[3], ortam)
        if t == "indeks":
            nesne = self.hesapla(n[1], ortam)
            idx = self.hesapla(n[2], ortam)
            if isinstance(nesne, dict):
                anahtar_kontrol(idx)
                if idx not in nesne:
                    raise BasitHata(f"Sözlükte {goster(idx, True)} anahtarı yok")
                return nesne[idx]
            if not isinstance(nesne, (list, str)):
                raise BasitHata(f"{tur_adi(nesne)} değerinin elemanına erişilemez")
            return nesne[indeks_duzelt(nesne, idx)]
        if t == "cagri":
            f = self.hesapla(n[1], ortam)
            args = [self.hesapla(a, ortam) for a in n[2]]
            return self.cagir(f, args)
        raise BasitHata(f"Bilinmeyen ifade: {t}")

    def cagir(self, f, args):
        tok = _AKTIF_YORUMLAYICI.set(self)
        try:
            if isinstance(f, Islev):
                en_az = sum(1 for _, v in f.params if v is None)
                en_cok = len(f.params)
                if not (en_az <= len(args) <= en_cok):
                    beklenen = f"{en_az}" if en_az == en_cok else f"{en_az}-{en_cok}"
                    raise BasitHata(f"'{f.ad}' işlevi {beklenen} değer bekliyor, {len(args)} verildi", kod="BAS403")
                yeni = Ortam(f.ortam)
                for idx, (p_ad, v_ast) in enumerate(f.params):
                    deger = args[idx] if idx < len(args) else self.hesapla(v_ast, yeni)
                    yeni.tanimla(p_ad, deger)
                eski = (self.dongu, self.islevde)
                self.dongu, self.islevde = 0, True
                try:
                    self.blok(f.govde, yeni)
                except Dondur as d:
                    return d.deger
                finally:
                    self.dongu, self.islevde = eski
                return None
            if callable(f):
                try:
                    return f(*args)
                except (BasitHata, RecursionError, BrokenPipeError):
                    raise
                except Exception as e:
                    raise BasitHata(f"'{getattr(f, 'basit_ad', '?')}' işlevi bu değerlerle çağrılamadı ({e})")
            raise BasitHata(f"{tur_adi(f)} değeri çağrılamaz", kod="BAS404")
        finally:
            _AKTIF_YORUMLAYICI.reset(tok)
