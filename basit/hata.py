"""Hata sınıfı ve hata kodları."""

# Hata kodları: mesaj metnine göre atanır. Sıra önemlidir, ilk eşleşen kazanır.
KOD_TABLOSU = [
    ("tanımlı değil", "BAS201"),        # tanımsız değişken/işlev, eklenti eksik
    ("bitti' ile kapatılmadı", "BAS101"),  # blok kapanmamış
    ("bekleniyordu", "BAS102"),         # beklenen simge yok
    ("Beklenmedik", "BAS103"),          # yanlış yerde simge
    ("Tanınmayan karakter", "BAS104"),  # bilinmeyen karakter
    ("Metin kapatılmadı", "BAS105"),    # tırnak kapanmamış
    ("sınır dışında", "BAS301"),        # indeks hatası
    ("Sıfıra bölme", "BAS302"),         # sıfıra bölme
    ("geçersiz", "BAS401"),             # tür hatası / geçersiz hedef
    ("çevrilemedi", "BAS402"),          # sayıya çevirme
    ("değer bekliyor", "BAS403"),       # işlev parametre sayısı
    ("eklenti", "BAS501"),              # eklenti hatası
    ("sadece", "BAS404"),               # yanlış tür için kullanım
    ("Çok derin", "BAS601"),            # sonsuz özyineleme
]


def kod_bul(mesaj):
    for parca, kod in KOD_TABLOSU:
        if parca in mesaj:
            return kod
    return "BAS999"


class BasitHata(Exception):
    def __init__(self, mesaj, satir=None, kod=None):
        super().__init__(mesaj)
        self.mesaj = mesaj
        self.satir = satir
        self.kod = kod or kod_bul(mesaj)
        self.kaynak_yolu = None
        self.kaynak_satiri = None
