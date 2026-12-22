"""Yerleşik eklentiler. Yeni bir yerleşik eklenti eklemek için:
1) bu klasöre bir modül ekle, içinde KAYIT = Eklenti(...) olsun,
2) aşağıdaki YERLESIK sözlüğüne kaydet."""
from basit.eklentiler import ag, basit3d, dosya, duzenli, grafik, json_eklenti, matematik, rastgele, sistem, zaman

YERLESIK = {
    "ag": ag.KAYIT,
    "basit3d": basit3d.KAYIT,
    "dosya": dosya.KAYIT,
    "duzenli": duzenli.KAYIT,
    "grafik": grafik.KAYIT,
    "json": json_eklenti.KAYIT,
    "matematik": matematik.KAYIT,
    "rastgele": rastgele.KAYIT,
    "sistem": sistem.KAYIT,
    "zaman": zaman.KAYIT,
}
