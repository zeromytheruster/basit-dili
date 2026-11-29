"""JSON eklentisi: metinden Basit değerine ve Basit değerinden JSON metnine dönüşüm."""
import json

from basit.eklenti import Eklenti
from basit.hata import BasitHata

KAYIT = Eklenti("json", "JSON okuma ve üretme işlevleri")


@KAYIT.islev("json_coz", "JSON metnini Basit sözlük veya listesine çevirir")
def _json_coz(metin):
    if not isinstance(metin, str):
        raise BasitHata("json_coz() metin ister", kod="BAS404")
    try:
        return json.loads(metin)
    except ValueError as e:
        raise BasitHata(f"Geçersiz JSON metni: {e}", kod="BAS401")


@KAYIT.islev("json_yap", "Basit değerini JSON metnine çevirir")
def _json_yap(deger, girinti=None):
    if girinti is not None and (not isinstance(girinti, int) or isinstance(girinti, bool) or girinti < 0):
        raise BasitHata("json_yap() girinti olarak negatif olmayan tam sayı ister", kod="BAS401")
    try:
        return json.dumps(deger, ensure_ascii=False, indent=girinti)
    except TypeError as e:
        raise BasitHata(f"Değer JSON'a çevrilemedi: {e}", kod="BAS401")
