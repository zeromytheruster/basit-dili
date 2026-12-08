"""Eklenti sistemi.

Bir eklenti, işlevlerini ve sabitlerini bir Eklenti nesnesinde toplayan
Python dosyasıdır. Minimum bir eklenti şuna benzer:

    from basit.eklenti import Eklenti

    KAYIT = Eklenti("selamlama", "Selamlama işlevleri")

    @KAYIT.islev("selamla", "Verilen adı selamlar")
    def _selamla(ad):
        return "Merhaba " + ad

Basit'te kullanmak için:  eklenti selamlama  ve sonra  selamla('Ali')

Eklenti aranırken önce yerleşik eklentilere (basit/eklentiler/), sonra
programın bulunduğu klasördeki eklentiler/ klasörüne bakılır.
"""
from contextvars import ContextVar
import hashlib
import importlib.util
import os
import threading

from basit.hata import BasitHata

# Çalışan yorumlayıcı. İşlev alan yerleşikler (donustur, suz vb.) onu kullanır.
AKTIF = [None]
_AKTIF_YORUMLAYICI = ContextVar("basit_aktif_yorumlayici", default=None)

_DOSYA_ONBELLEGI = {}
_DOSYA_ONBELLEGI_KILIDI = threading.RLock()
MAX_EKLENTI_BOYUTU = 2 * 1024 * 1024


def aktif_yorumlayici():
    """Geçerli bağlamda çalışan Yorumlayici örneğini döndürür."""
    return _AKTIF_YORUMLAYICI.get() or AKTIF[0]


class Eklenti:
    def __init__(self, ad, aciklama=""):
        self.ad = ad
        self.aciklama = aciklama
        self.islevler = {}
        self.sabitler = {}
        self.belgeler = {}

    def islev(self, ad, aciklama=""):
        """Bir Python işlevini Basit işlevi olarak kaydeder (dekoratör)."""
        self._ad_kontrol(ad)

        def kaydet(f):
            if not callable(f):
                raise TypeError(f"'{ad}' eklentisi için callable bir işlev gerekli")
            if ad in self.islevler or ad in self.sabitler:
                raise ValueError(f"'{ad}' adı eklentide birden fazla kez kullanılmış")
            f.basit_ad = ad
            self.islevler[ad] = f
            self.belgeler[ad] = aciklama
            return f
        return kaydet

    def sabit(self, ad, deger, aciklama=""):
        """Bir sabit (ör. pi) kaydeder."""
        self._ad_kontrol(ad)
        if ad in self.islevler or ad in self.sabitler:
            raise ValueError(f"'{ad}' adı eklentide birden fazla kez kullanılmış")
        self.sabitler[ad] = deger
        self.belgeler[ad] = aciklama

    @staticmethod
    def _ad_kontrol(ad):
        if not isinstance(ad, str) or not ad.isidentifier():
            raise ValueError("Eklenti işlevi ve sabit adı geçerli bir ad olmalı")

    def tumu(self):
        cakisanlar = self.islevler.keys() & self.sabitler.keys()
        if cakisanlar:
            adlar = ", ".join(sorted(cakisanlar))
            raise BasitHata(
                f"Eklenti işlevi ve sabit adı çakışıyor: {adlar}", kod="BAS501"
            )
        return {**self.islevler, **self.sabitler}


def eklenti_dosyasindan(yol):
    """Verilen .py dosyasını yükler ve içindeki KAYIT nesnesini döndürür."""
    anahtar = os.path.realpath(yol)
    ad = os.path.splitext(os.path.basename(anahtar))[0]
    try:
        with open(anahtar, "rb") as dosya:
            kaynak = dosya.read(MAX_EKLENTI_BOYUTU + 1)
    except OSError as e:
        raise BasitHata(f"'{ad}' eklentisi okunamadı: {e}", kod="BAS501")
    if len(kaynak) > MAX_EKLENTI_BOYUTU:
        raise BasitHata(
            f"'{ad}' eklentisi {MAX_EKLENTI_BOYUTU} bayt boyut sınırını aşıyor", kod="BAS501"
        )
    dosya_imzasi = hashlib.sha256(kaynak).digest()

    with _DOSYA_ONBELLEGI_KILIDI:
        onbellek = _DOSYA_ONBELLEGI.get(anahtar)
        if onbellek and onbellek[0] == dosya_imzasi:
            return onbellek[1]

        # Dosyanın tam yolu modül adına katılır; aynı adlı iki proje eklentisi
        # birbirini ezmez. İçerik özeti, mtime/uzunluk aynı kalsa bile değişikliği
        # yakalar. sys.modules kaydı dataclass gibi araçlar için exec öncesinde yapılır.
        karmasik = hashlib.sha256(os.fsencode(anahtar)).hexdigest()[:16]
        modul_adi = f"basit_eklenti_{ad}_{karmasik}"
        try:
            spec = importlib.util.spec_from_file_location(modul_adi, anahtar)
            if spec is None or spec.loader is None:
                raise ImportError("Python modülü yükleyicisi bulunamadı")
            modul = importlib.util.module_from_spec(spec)
            import sys
            sys.modules[modul_adi] = modul
            try:
                kod = compile(kaynak, anahtar, "exec")
                exec(kod, modul.__dict__)
            except Exception:
                sys.modules.pop(modul_adi, None)
                raise
        except Exception as e:
            raise BasitHata(f"'{ad}' eklentisi yüklenemedi: {e}", kod="BAS501")

        kayit = getattr(modul, "KAYIT", None)
        if not isinstance(kayit, Eklenti):
            sys.modules.pop(modul_adi, None)
            raise BasitHata(f"'{ad}' eklentisinde KAYIT = Eklenti(...) tanımlı değil", kod="BAS501")

        eski = _DOSYA_ONBELLEGI.get(anahtar)
        if eski:
            sys.modules.pop(eski[2], None)
        _DOSYA_ONBELLEGI[anahtar] = (dosya_imzasi, kayit, modul_adi)
        return kayit


def eklenti_bul(ad, kok=None):
    """Adı verilen eklentiyi bulur: önce yerleşikler, sonra kok/eklentiler/."""
    from basit.eklentiler import YERLESIK  # döngüsel içe aktarımı önlemek için burada

    if ad in YERLESIK:
        return YERLESIK[ad]
    if kok:
        yol = os.path.join(kok, "eklentiler", ad + ".py")
        if os.path.isfile(yol):
            return eklenti_dosyasindan(yol)
    yerlesikler = ", ".join(sorted(YERLESIK))
    raise BasitHata(
        f"'{ad}' adlı eklenti yok. Yerleşik eklentiler: {yerlesikler}. "
        f"Kendi eklentin için programın yanına eklentiler/{ad}.py koyabilirsin",
        kod="BAS501",
    )
