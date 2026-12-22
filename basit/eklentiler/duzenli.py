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


def _turkce_buyuk(metin):
    return metin.replace("i", "İ").replace("ı", "I").upper()


def _turkce_kucuk(metin):
    return metin.replace("I", "ı").replace("İ", "i").lower()


def _turkce_baslik(metin):
    return re.sub(r"[^\W\d_]+", lambda m: _turkce_buyuk(m.group()[:1]) +
                  _turkce_kucuk(m.group()[1:]), metin)


# ==================== MEVCUT İŞLEVLER ====================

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


# ==================== METİN İŞLEME İYİLEŞTİRMELERİ ====================

@KAYIT.islev("metin_uzunlugu", "Metnin karakter sayısını döndürür")
def _uzunluk(metin):
    """Metnin uzunluğunu (karakter sayısı) döndürür."""
    _metin_kontrol(metin, "metin_uzunlugu")
    return len(metin)


@KAYIT.islev("alt_metin", "Belirli karakter aralığından alt metni alır")
def _alt_metin(metin, baslangic=None, bitis=None):
    """Metnin belirli bir aralığını döndürür (slice benzeri)."""
    _metin_kontrol(metin, "alt_metin")
    if any(v is not None and (not isinstance(v, int) or isinstance(v, bool))
           for v in (baslangic, bitis)):
        raise BasitHata("alt_metin() tam sayı sınırları ister", kod="BAS404")
    return metin[baslangic:bitis]


@KAYIT.islev("kelime_basliklari", "Her kelimenin ilk harfini büyütür")
def _buyuk_harf(metin):
    """Metnin her kelimesinin ilk harfini büyütür."""
    _metin_kontrol(metin, "kelime_basliklari")
    return _turkce_baslik(metin)


@KAYIT.islev("cumle_basligi", "Metnin ilk harfini büyütür, kalanını küçük yapar")
def _kucuk_harf(metin):
    """Metnin ilk kelimesini büyük, geri kalanını küçük yapar."""
    _metin_kontrol(metin, "cumle_basligi")
    return _turkce_buyuk(metin[:1]) + _turkce_kucuk(metin[1:])


@KAYIT.islev("sadece_baslik", "Metni sadece başlık (title case) formatına getirir")
def _sadece_baslik(metin):
    """Metni title case formatına getirir."""
    _metin_kontrol(metin, "sadece_baslik")
    return _turkce_baslik(metin)


@KAYIT.islev("alt_metinler", "Metindeki tüm alt metinleri (kelimeleri) döndürür")
def _alt_metinler(metin):
    """Metni kelime veya karakter aralıklarına böler."""
    _metin_kontrol(metin, "alt_metinler")
    return metin.split()


@KAYIT.islev("iceriyor_mi", "Metnin belirli bir karakteri/kelimeyi içerip içermediğini söyler")
def _iceriyor_mi(metin, aranan):
    """Metnin 'aranan' karakter veya kelimeyi içerip içermediğini döndürür."""
    _metin_kontrol(metin, "iceriyor_mi")
    if not isinstance(aranan, str):
        raise BasitHata("iceriyor_mi() metin ister", kod="BAS404")
    return aranan in metin


@KAYIT.islev("sadece_baslangic", "Metnin sadece başlangıcını döndürür (ilk N karakter)")
def _sadece_baslangic(metin, sayi):
    """Metnin ilk 'sayi' karakterini döndürür."""
    _metin_kontrol(metin, "sadece_baslangic")
    if not isinstance(sayi, int) or isinstance(sayi, bool) or sayi < 0:
        raise BasitHata("sadece_baslangic() negatif olmayan tam sayı ister", kod="BAS404")
    return metin[:sayi]


@KAYIT.islev("sadece_bitis", "Metnin sadece sonunu döndürür (son N karakter)")
def _sadece_bitis(metin, sayi):
    """Metnin son 'sayi' karakterini döndürür."""
    _metin_kontrol(metin, "sadece_bitis")
    if not isinstance(sayi, int) or isinstance(sayi, bool) or sayi < 0:
        raise BasitHata("sadece_bitis() negatif olmayan tam sayı ister", kod="BAS404")
    return metin[-sayi:] if sayi else ""


@KAYIT.islev("bosluk_sil", "Metindeki tüm boşlukları siler")
def _bosluk_sil(metin):
    """Metindeki tüm boşlukları (space, tab, newline) siler."""
    _metin_kontrol(metin, "bosluk_sil")
    return metin.replace(" ", "").replace("\t", "").replace("\n", "")


@KAYIT.islev("alt_cizgi_degistir", "Metindeki alt çizgileri (-) üst çizgi (_) ile değiştirir")
def _alt_cizgi_degistir(metin):
    """Metindeki tüm '-' karakterlerini '_' ile değiştirir."""
    _metin_kontrol(metin, "alt_cizgi_degistir")
    return metin.replace("-", "_")


@KAYIT.islev("nokta_virgul_degistir", "Metindeki noktalı virgülleri (;) nokta (.) ile değiştirir")
def _nokta_virgul_degistir(metin):
    """Metindeki tüm ';' karakterlerini '.' ile değiştirir."""
    _metin_kontrol(metin, "nokta_virgul_degistir")
    return metin.replace(";", ".")


@KAYIT.islev("karakter_sayisi", "Belirli bir karakterin metinde kaç kez geçtiğini döndürür")
def _karakter_sayisi(metin, karakter):
    """Metnin 'karakter' karakterini kaç kez içerdiğini döndürür."""
    _metin_kontrol(metin, "karakter_sayisi")
    if not isinstance(karakter, str) or len(karakter) != 1:
        raise BasitHata("karakter_sayisi() tek bir karakter ister", kod="BAS404")
    return metin.count(karakter)


@KAYIT.islev("kelime_sayisi", "Metindeki kelime sayısını döndürür")
def _kelime_sayisi(metin):
    """Metindeki kelime (boşlukla ayrılmış) sayısını döndürür."""
    _metin_kontrol(metin, "kelime_sayisi")
    return len(metin.split())


@KAYIT.islev("satir_bol", "Metni satırlara böler (newline ile)")
def _satir_bol(metin):
    """Metni newline karakterlerine göre satırlara böler."""
    _metin_kontrol(metin, "satir_bol")
    return metin.split("\n")


@KAYIT.islev("satir_sayi", "Metnin kaç satır olduğunu döndürür")
def _satir_sayi(metin):
    """Metnin kaç satır olduğunu (newline ile) döndürür."""
    _metin_kontrol(metin, "satir_sayi")
    return len(metin.split("\n"))


@KAYIT.islev("sadece_basliklar", "Metindeki sadece başlık kelimelerini döndürür (ilk harfi büyük olan)")
def _sadece_basliklar(metin):
    """Metnin ilk harfi büyük olan kelimelerini döndürür."""
    _metin_kontrol(metin, "sadece_basliklar")
    return [kelime for kelime in metin.split() if kelime and kelime[0].isupper()]


@KAYIT.islev("sadece_kucuk", "Metindeki sadece küçük harfli kelimeleri döndürür")
def _sadece_kucuk(metin):
    """Metnin tamamen küçük harfli kelimelerini döndürür."""
    _metin_kontrol(metin, "sadece_kucuk")
    return [kelime for kelime in metin.split() if kelime and kelime.islower()]


@KAYIT.islev("sayi_bul", "Metindeki tüm sayıları bulur ve döndürür (liste)")
def _sayi_bul(metin):
    """Metindeki tüm sayıları bulup liste olarak döndürür."""
    _metin_kontrol(metin, "sayi_bul")
    import re
    return [int(x) for x in re.findall(r'\d+', metin)]


@KAYIT.islev("email_degistir", "Metindeki tüm email adreslerini değiştirir")
def _email_degistir(metin, yeni):
    """Metindeki tüm email adreslerini 'yeni' ile değiştirir."""
    _metin_kontrol(metin, "email_degistir")
    _metin_kontrol(yeni, "email_degistir")
    pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    try:
        return re.sub(pattern, yeni, metin)
    except re.error as e:
        raise BasitHata(f"Geçersiz email değiştirme kalıbı: {e}", kod="BAS401")


@KAYIT.islev("tel_degistir", "Metindeki tüm telefon numaralarını değiştirir")
def _tel_degistir(metin, yeni):
    """Metindeki tüm telefon numaralarını 'yeni' ile değiştirir."""
    _metin_kontrol(metin, "tel_degistir")
    _metin_kontrol(yeni, "tel_degistir")
    pattern = r'\+?[\d\s\-()]{10,20}'
    try:
        return re.sub(pattern, yeni, metin)
    except re.error as e:
        raise BasitHata(f"Geçersiz telefon değiştirme kalıbı: {e}", kod="BAS401")


@KAYIT.islev("url_degistir", "Metindeki tüm URL adreslerini değiştirir")
def _url_degistir(metin, yeni):
    """Metindeki tüm URL adreslerini 'yeni' ile değiştirir."""
    _metin_kontrol(metin, "url_degistir")
    _metin_kontrol(yeni, "url_degistir")
    pattern = r'https?://[^\s]+'
    try:
        return re.sub(pattern, yeni, metin)
    except re.error as e:
        raise BasitHata(f"Geçersiz URL değiştirme kalıbı: {e}", kod="BAS401")


@KAYIT.islev("baslangic_desen", "Metnin başlangıcında desene uyan metin var mı döndürür")
def _baslangic_desen(desen, metin):
    """Metnin başlangıcında 'desen' var mı kontrol eder."""
    _metin_kontrol(desen, "baslangic_desen")
    _metin_kontrol(metin, "baslangic_desen")
    return bool(_derle(desen).match(metin))


@KAYIT.islev("bitis_desen", "Metnin sonunda desene uyan metin var mı döndürür")
def _bitis_desen(desen, metin):
    """Metnin sonunda 'desen' var mı kontrol eder."""
    _metin_kontrol(desen, "bitis_desen")
    _metin_kontrol(metin, "bitis_desen")
    return bool(_derle("(?:" + desen + r")\Z").search(metin))


@KAYIT.islev("kelime_degistir", "Metindeki belirli kelimeleri değiştirir (case-insensitive)")
def _kelime_degistir(metin, eslesen, degistir):
    """Metnin 'eslesen' kelimesini 'degistir' ile değiştirir (büyük/küçük harf duyarlı değil)."""
    _metin_kontrol(metin, "kelime_degistir")
    if not isinstance(eslesen, str) or not isinstance(degistir, str):
        raise BasitHata("kelime_degistir() metin parametreleri ister", kod="BAS404")
    pattern = re.compile(re.escape(eslesen), re.IGNORECASE)
    try:
        return pattern.sub(lambda _: degistir, metin)
    except re.error as e:
        raise BasitHata(f"Geçersiz kelime değiştirme kalıbı: {e}", kod="BAS401")


@KAYIT.islev("kelimeleri_bol", "Metni kelimelere böler (boşlukla ayrılmış)")
def _kelimeleri_bol(metin):
    """Metni boşluklarla ayırıp liste olarak döndürür."""
    _metin_kontrol(metin, "kelimeleri_bol")
    return metin.split()


@KAYIT.islev("satirlari_bol", "Metni satırlara böler (newline ile)")
def _satirlari_bol(metin):
    """Metni newline karakterleriyle ayırıp liste olarak döndürür."""
    _metin_kontrol(metin, "satirlari_bol")
    return metin.split("\n")


@KAYIT.islev("kelime_uzunlugu", "Belirli bir kelimenin uzunluğunu (karakter sayısı) döndürür")
def _kelime_uzunlugu(kelime):
    """Kelimenin karakter sayısını döndürür."""
    if not isinstance(kelime, str):
        raise BasitHata("kelime_uzunlugu() metin ister", kod="BAS404")
    return len(kelime)


@KAYIT.islev("baslik_degistir", "Metnin başındaki karakteri değiştirir (ilk harf büyük/küçük)")
def _baslik_degistir(metin, buyuk=True):
    """Metnin ilk harfini büyütür veya küçültür."""
    _metin_kontrol(metin, "baslik_degistir")
    if not isinstance(buyuk, bool):
        raise BasitHata("baslik_degistir() boolean ister", kod="BAS404")
    if buyuk:
        return metin[0].upper() + metin[1:] if len(metin) > 1 else metin.upper()
    return metin[0].lower() + metin[1:] if len(metin) > 1 else metin.lower()


@KAYIT.islev("kelime_degilse", "Metnin başındaki veya sonundaki boşlukları siler (strip benzeri)")
def _kelime_degilse(metin):
    """Metnin başındaki ve sonundaki boşlukları siler."""
    _metin_kontrol(metin, "kelime_degilse")
    return metin.strip()


@KAYIT.islev("baslangic_metni", "Metnin başındaki ilk kelimeyi döndürür")
def _baslangic_metni(metin):
    """Metnin ilk kelimesini döndürür."""
    _metin_kontrol(metin, "baslangic_metni")
    kelimeler = metin.split()
    return kelimeler[0] if kelimeler else None


@KAYIT.islev("bitis_metni", "Metnin sonundaki kelimeyi döndürür")
def _bitis_metni(metin):
    """Metnin son kelimesini döndürür."""
    _metin_kontrol(metin, "bitis_metni")
    kelimeler = metin.split()
    return kelimeler[-1] if kelimeler else None
