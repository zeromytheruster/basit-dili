"""Yerleşik eklentiler. Yeni bir yerleşik eklenti eklemek için:
1) bu klasöre bir modül ekle, içinde KAYIT = Eklenti(...) olsun,
2) aşağıdaki YERLESIK sözlüğüne kaydet."""
from basit.eklentiler import dosya, matematik, rastgele, zaman

YERLESIK = {
    "matematik": matematik.KAYIT,
    "rastgele": rastgele.KAYIT,
    "dosya": dosya.KAYIT,
    "zaman": zaman.KAYIT,
}
