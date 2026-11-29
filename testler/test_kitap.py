"""docs/temel-kitap.md içindeki örneklerin gerçekten doğru çalıştığını denetler.

- ```basit bloğu, hemen altında ```cikti bloğu varsa program çalıştırılır ve
  çıktı birebir karşılaştırılır.
- ```basit bloğunun çıktısı yoksa yalnızca sözdizimi denetlenir.
"""
import contextlib
import io
import os
import re
import sys
import tempfile
import unittest

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, KOK)

from basit import cli  # noqa: E402

KITAP = os.path.join(KOK, "docs", "temel-kitap.md")


def bloklari_oku(yol):
    """(kod, beklenen_cikti_veya_None, satir_no) listesi döndürür."""
    with open(yol, encoding="utf-8") as f:
        satirlar = f.read().split("\n")
    bloklar = []
    i = 0
    while i < len(satirlar):
        if satirlar[i].strip() == "```basit":
            baslangic = i + 1
            j = baslangic
            while satirlar[j].strip() != "```":
                j += 1
            kod = "\n".join(satirlar[baslangic:j])
            # hemen ardından (boş satır olmadan) bir ```cikti bloğu geliyor mu?
            k = j + 1
            cikti = None
            while k < len(satirlar) and satirlar[k].strip() == "":
                k += 1
            if k < len(satirlar) and satirlar[k].strip() == "```cikti":
                m = k + 1
                while satirlar[m].strip() != "```":
                    m += 1
                cikti = "\n".join(satirlar[k + 1:m])
                i = m + 1
            else:
                i = j + 1
            bloklar.append((kod, cikti, baslangic + 1))
        else:
            i += 1
    return bloklar


def calistir_kod(kod):
    """Kodu geçici bir dosyada çalıştırır, ekran çıktısını ve dönüş kodunu verir."""
    with tempfile.TemporaryDirectory() as klasor:
        yol = os.path.join(klasor, "ornek.basit")
        with open(yol, "w", encoding="utf-8") as f:
            f.write(kod + "\n")
        cikti = io.StringIO()
        with contextlib.redirect_stdout(cikti):
            sonuc = cli.dosya_calistir(yol)
        return cikti.getvalue(), sonuc


class KitapOrnekleri(unittest.TestCase):
    def test_kitap_bloklari_bulunuyor(self):
        bloklar = bloklari_oku(KITAP)
        self.assertGreaterEqual(len(bloklar), 15, "kitapta yeterli örnek yok")

    def test_ornekler_calisiyor_ve_ciktilar_dogru(self):
        for kod, beklenen, satir in bloklari_oku(KITAP):
            if beklenen is None:
                continue
            with self.subTest(satir=satir):
                gercek, sonuc = calistir_kod(kod)
                if "Hata (satır" in beklenen:
                    # Hata örneklerinde amaç hatanın gösterilmesidir
                    self.assertEqual(sonuc, 1, f"satır {satir}: hata bekleniyordu")
                else:
                    self.assertEqual(sonuc, 0, f"satır {satir}: program hata verdi:\n{gercek}")
                self.assertEqual(gercek.strip(), beklenen.strip(), f"satır {satir}")

    def test_cikti_olmayan_ornekler_sozdizimi_temiz(self):
        from basit.cli import lint_calistir
        for kod, beklenen, satir in bloklari_oku(KITAP):
            if beklenen is not None:
                continue
            with self.subTest(satir=satir):
                cikti = io.StringIO()
                with contextlib.redirect_stdout(cikti):
                    kod_sonuc = lint_calistir(kod)
                self.assertEqual(kod_sonuc, 0, f"satır {satir}: sözdizimi hatası: {cikti.getvalue()}")


if __name__ == "__main__":
    unittest.main()
