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
import importlib.util
import os

from basit.hata import BasitHata

# Çalışan yorumlayıcı. İşlev alan yerleşikler (donustur, suz vb.) onu kullanır.
AKTIF = [None]
_AKTIF_YORUMLAYICI = ContextVar("basit_aktif_yorumlayici", default=None)

_DOSYA_ONBELLEGI = {}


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
        def kaydet(f):
            f.basit_ad = ad
            self.islevler[ad] = f
            self.belgeler[ad] = aciklama
            return f
        return kaydet

    def sabit(self, ad, deger, aciklama=""):
        """Bir sabit (ör. pi) kaydeder."""
        self.sabitler[ad] = deger
        self.belgeler[ad] = aciklama

    def tumu(self):
        return {**self.islevler, **self.sabitler}


def eklenti_dosyasindan(yol):
    """Verilen .py dosyasını yükler ve içindeki KAYIT nesnesini döndürür."""
    anahtar = os.path.abspath(yol)
    if anahtar in _DOSYA_ONBELLEGI:
        return _DOSYA_ONBELLEGI[anahtar]

    ad = os.path.splitext(os.path.basename(yol))[0]
    try:
        spec = importlib.util.spec_from_file_location("basit_eklenti_" + ad, yol)
        modul = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modul)
    except Exception as e:
        raise BasitHata(f"'{ad}' eklentisi yüklenemedi: {e}", kod="BAS501")

    kayit = getattr(modul, "KAYIT", None)
    if not isinstance(kayit, Eklenti):
        raise BasitHata(f"'{ad}' eklentisinde KAYIT = Eklenti(...) tanımlı değil", kod="BAS501")

    _DOSYA_ONBELLEGI[anahtar] = kayit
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
