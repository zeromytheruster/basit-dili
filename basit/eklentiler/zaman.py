"""Zaman eklentisi."""
import time
from datetime import date, timedelta

from basit.degerler import sayi_mi
from basit.eklenti import Eklenti
from basit.hata import BasitHata

KAYIT = Eklenti("zaman", "Zaman, tarih ve bekleme işlevleri")


@KAYIT.islev("simdi", "Şu anki zamanı saniye cinsinden verir (süre ölçmek için)")
def _simdi():
    return time.time()


@KAYIT.islev("bekle", "Belirtilen saniye kadar bekler")
def _bekle(saniye):
    if not sayi_mi(saniye) or saniye < 0:
        raise BasitHata("bekle() negatif olmayan bir sayı ister", kod="BAS404")
    time.sleep(saniye)


@KAYIT.islev("tarih", "Bugünün tarihini gün.ay.yıl biçiminde verir")
def _tarih():
    return time.strftime("%d.%m.%Y")


@KAYIT.islev("saat", "Şu anki saati saat:dakika:saniye biçiminde verir")
def _saat():
    return time.strftime("%H:%M:%S")


@KAYIT.islev("gun_adi", "Bugünün gün adını verir (Pazartesi, Salı, vb.)")
def _gun_adi():
    gunlar = ["Pazar", "Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi"]
    return gunlar[(time.localtime().tm_wday + 1) % 7]


@KAYIT.islev("ay_adi", "Bugünün ay adını verir (Ocak, Şubat, vb.)")
def _ay_adi():
    aylar = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
             "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
    return aylar[time.localtime().tm_mon - 1]


@KAYIT.islev("yil", "Bugünün yılını verir (4 haneli)")
def _yil():
    return time.strftime("%Y")


@KAYIT.islev("gun_sayisi", "Yıldan bu yana geçen gün sayısını verir")
def _gun_sayisi():
    return int(time.strftime("%j"))


@KAYIT.islev("hafta_sayisi", "Yıldaki hafta numarasını verir (ISO 8601)")
def _hafta_sayisi():
    return date.today().isocalendar().week


def _tarih_ayristir(tarih, islev):
    if not isinstance(tarih, str):
        raise BasitHata(f"{islev}() 'gg.aa.yyyy' biçiminde tarih metni ister", kod="BAS404")
    try:
        return time.strptime(tarih, "%d.%m.%Y")
    except ValueError:
        raise BasitHata(f"{islev}() geçerli bir 'gg.aa.yyyy' tarihi ister", kod="BAS404")


@KAYIT.islev("gunu_al", "Tarihten sadece günü alır (1-31)")
def _gunu_al(tarih):
    return _tarih_ayristir(tarih, "gunu_al").tm_mday


@KAYIT.islev("ayi_al", "Tarihten sadece ayı alır (1-12)")
def _ayi_al(tarih):
    return _tarih_ayristir(tarih, "ayi_al").tm_mon


@KAYIT.islev("yili_al", "Tarihten sadece yılı alır")
def _yili_al(tarih):
    return _tarih_ayristir(tarih, "yili_al").tm_year


@KAYIT.islev("saniye_degilse", "Belirtilen saniyeden bu yana geçen süreyi bekler")
def _saniye_degilse(saniye):
    if not sayi_mi(saniye) or saniye < 0:
        raise BasitHata("saniye_degilse() negatif olmayan bir sayı ister", kod="BAS404")
    time.sleep(saniye)


KAYIT.sabit("bugun", time.strftime("%d.%m.%Y"), "Bugünün tarih metni (gün.ay.yıl)")
KAYIT.sabit("saat_simdi", time.strftime("%H:%M:%S"), "Modül yüklenirken alınan saat metni")


@KAYIT.islev("tarih_ekle", "Tarihe gün ekler. Tarih biçimi gg.aa.yyyy.")
def _tarih_ekle(tarih, gun):
    if not isinstance(gun, int) or isinstance(gun, bool):
        raise BasitHata("tarih_ekle() tam sayı gün ister", kod="BAS404")
    t = _tarih_ayristir(tarih, "tarih_ekle")
    try:
        sonuc = date(t.tm_year, t.tm_mon, t.tm_mday) + timedelta(days=gun)
    except (OverflowError, ValueError):
        raise BasitHata("tarih_ekle() tarih sınırını aştı", kod="BAS404")
    return f"{sonuc.day:02d}.{sonuc.month:02d}.{sonuc.year:04d}"


@KAYIT.islev("tarih_farki", "İki tarih arasındaki gün farkını verir. İkinci tarihten ilki çıkarılır.")
def _tarih_farki(ilki, ikincisi):
    a = _tarih_ayristir(ilki, "tarih_farki")
    b = _tarih_ayristir(ikincisi, "tarih_farki")
    return (date(b.tm_year, b.tm_mon, b.tm_mday) -
            date(a.tm_year, a.tm_mon, a.tm_mday)).days


@KAYIT.islev("artik_yil_mi", "Verilen yılın artık yıl olup olmadığını söyler.")
def _artik_yil_mi(yil):
    if not isinstance(yil, int) or isinstance(yil, bool) or not 1 <= yil <= 9999:
        raise BasitHata("artik_yil_mi() 1 ile 9999 arasında tam sayı ister", kod="BAS404")
    return yil % 4 == 0 and (yil % 100 != 0 or yil % 400 == 0)
