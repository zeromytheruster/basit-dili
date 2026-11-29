"""Dosya eklentisi: dosya okuma, yazma ve silme."""
import os

from basit.degerler import goster
from basit.eklenti import Eklenti
from basit.hata import BasitHata

KAYIT = Eklenti("dosya", "Dosya okuma, yazma, ekleme ve silme (UTF-8)")


@KAYIT.islev("dosya_oku", "Dosyanın tüm içeriğini metin olarak verir")
def _dosya_oku(yol):
    try:
        with open(yol, encoding="utf-8") as f:
            return f.read()
    except OSError:
        raise BasitHata(f"Dosya okunamadı: {goster(yol)}")


@KAYIT.islev("dosya_yaz", "Dosyaya metni yazar. Dosya varsa üzerine yazar.")
def _dosya_yaz(yol, metin):
    try:
        with open(yol, "w", encoding="utf-8") as f:
            f.write(goster(metin))
    except OSError:
        raise BasitHata(f"Dosyaya yazılamadı: {goster(yol)}")


@KAYIT.islev("dosya_ekle", "Metni dosyanın sonuna ekler")
def _dosya_ekle(yol, metin):
    try:
        with open(yol, "a", encoding="utf-8") as f:
            f.write(goster(metin))
    except OSError:
        raise BasitHata(f"Dosyaya yazılamadı: {goster(yol)}")


@KAYIT.islev("dosya_var_mi", "Dosya var mı? Doğru ya da yanlış verir.")
def _dosya_var_mi(yol):
    return os.path.exists(yol)


@KAYIT.islev("dosya_sil", "Dosyayı siler")
def _dosya_sil(yol):
    try:
        os.remove(yol)
    except OSError:
        raise BasitHata(f"Dosya silinemedi: {goster(yol)}")
