"""Düzenli ifadeler (regex) eklentisi."""
import re

from basit.eklenti import Eklenti
from basit.hata import BasitHata

KAYIT = Eklenti("duzenli", "Düzenli ifadeler (regex) ile metin arama ve değiştirme")


def _metin_kontrol(deger, ad):
    if not isinstance(deger, str):
        raise BasitHata(f"{ad}() metin ister", kod="BAS404")


def _derle(desen):
    try:
        return re.compile(desen)
    except re.error as e:
        raise BasitHata(f"Geçersiz düzenli ifade deseni: {e}", kod="BAS401")


@KAYIT.islev("eslesir_mi", "Desenin metnin içinde geçip geçmediğini söyler")
def _eslesir_mi(desen, metin):
    _metin_kontrol(desen, "eslesir_mi")
    _metin_kontrol(metin, "eslesir_mi")
    return bool(_derle(desen).search(metin))


@KAYIT.islev("eslesen", "Metinde desene uyan ilk parçayı verir, yoksa bos döndürür")
def _eslesen(desen, metin):
    _metin_kontrol(desen, "eslesen")
    _metin_kontrol(metin, "eslesen")
    m = _derle(desen).search(metin)
    return m.group(0) if m else None


@KAYIT.islev("tumunu_bul", "Metinde desene uyan tüm parçaları liste olarak verir")
def _tumunu_bul(desen, metin):
    _metin_kontrol(desen, "tumunu_bul")
    _metin_kontrol(metin, "tumunu_bul")
    return [m.group(0) for m in _derle(desen).finditer(metin)]


@KAYIT.islev("desen_degistir", "Metinde desene uyan tüm parçaları yeni metinle değiştirir")
def _desen_degistir(desen, yeni, metin):
    _metin_kontrol(desen, "desen_degistir")
    _metin_kontrol(yeni, "desen_degistir")
    _metin_kontrol(metin, "desen_degistir")
    try:
        return _derle(desen).sub(yeni, metin)
    except re.error as e:
        raise BasitHata(f"Geçersiz değiştirme kalıbı: {e}", kod="BAS401")
