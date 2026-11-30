"""Eklenti sistemi testleri.

Çalıştırmak için proje klasöründe:
    python -m unittest discover -s testler -v
"""
import contextlib
import io
import os
import sys
import tempfile
import unittest
from unittest import mock

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, KOK)

from basit.hata import BasitHata  # noqa: E402
from basit.lexer import lexer  # noqa: E402
from basit.ayristirici import Ayristirici  # noqa: E402
from basit.yorumlayici import Yorumlayici  # noqa: E402


def calistir(kaynak, kok=None):
    cikti = io.StringIO()
    hata = None
    with mock.patch("builtins.input", lambda *a: "0"), contextlib.redirect_stdout(cikti):
        try:
            Yorumlayici(kok=kok).calistir(Ayristirici(lexer(kaynak)).program())
        except BasitHata as e:
            hata = e
    return cikti.getvalue(), hata


class YerlesikEklentiler(unittest.TestCase):
    def test_matematik_sabit_ve_islev(self):
        out, hata = calistir("eklenti matematik\nyaz(karekok(16), yuvarla(pi, 2))")
        self.assertIsNone(hata)
        self.assertEqual(out, "4 3.14\n")

    def test_eklenti_yuklenmezse_islev_yok(self):
        _, hata = calistir("yaz(karekok(16))")
        self.assertEqual(hata.kod, "BAS201")

    def test_bilinmeyen_eklenti(self):
        _, hata = calistir("eklenti olmayan")
        self.assertEqual(hata.kod, "BAS501")
        self.assertIn("Yerleşik eklentiler", hata.mesaj)

    def test_json_ve_sistem_eklentileri(self):
        out, hata = calistir(
            "eklenti json\n"
            "eklenti sistem\n"
            "v = json_coz('\\{\"ad\": \"Basit\"}')\n"
            "yaz(v['ad'], json_yap([1, 2]), isletim_sistemi() != '')\n"
        )
        self.assertIsNone(hata)
        self.assertEqual(out, "Basit [1, 2] dogru\n")

    def test_ice_aktar_cok_dosyali(self):
        with tempfile.TemporaryDirectory() as k:
            with open(os.path.join(k, "yardimci.basit"), "w", encoding="utf-8") as f:
                f.write("islev selam(ad)\n    dondur 'Merhaba ' + ad\nbitti\n")
            out, hata = calistir("ice_aktar 'yardimci.basit'\nyaz(selam('Dünya'))\n", kok=k)
            self.assertIsNone(hata)
            self.assertEqual(out, "Merhaba Dünya\n")

    def test_dilimleme_varsayilan_isimsiz_ve_duzenli(self):
        out, hata = calistir(
            "eklenti duzenli\n"
            "sayilar = [10, 20, 30, 40]\n"
            "yaz(sayilar[1:3], 'merhaba'[:3])\n"
            "islev selam(ad='Dünya')\n"
            "    dondur 'Selam ' + ad\n"
            "bitti\n"
            "yaz(selam(), selam('Ali'))\n"
            "yaz(donustur([1, 2, 3], islev(x) -> x * 2))\n"
            "m = '''satir1\n"
            "satir2'''\n"
            "yaz(eslesir_mi('satir2', m), tumunu_bul('[0-9]+', m))\n"
        )
        self.assertIsNone(hata)
        self.assertEqual(
            out,
            "[20, 30] mer\n"
            "Selam Dünya Selam Ali\n"
            "[2, 4, 6]\n"
            "dogru ['1', '2']\n",
        )


class ProjeEklentileri(unittest.TestCase):
    def proje_olustur(self, klasor, ad, icerik):
        ed = os.path.join(klasor, "eklentiler")
        os.makedirs(ed, exist_ok=True)
        with open(os.path.join(ed, ad + ".py"), "w", encoding="utf-8") as f:
            f.write(icerik)

    def test_proje_eklentisi_yuklenir(self):
        with tempfile.TemporaryDirectory() as k:
            self.proje_olustur(k, "selamlama", (
                "from basit.eklenti import Eklenti\n"
                "KAYIT = Eklenti('selamlama', 'Test')\n"
                "@KAYIT.islev('selamla', 'Selamlar')\n"
                "def _s(ad):\n"
                "    return 'Merhaba ' + ad\n"
                "KAYIT.sabit('uc', 3, 'Üç')\n"
            ))
            out, hata = calistir("eklenti selamlama\nyaz(selamla('Ali'), uc)", kok=k)
            self.assertIsNone(hata)
            self.assertEqual(out, "Merhaba Ali 3\n")

    def test_kayit_yoksa_hata(self):
        with tempfile.TemporaryDirectory() as k:
            self.proje_olustur(k, "bozuk", "x = 1\n")
            _, hata = calistir("eklenti bozuk", kok=k)
            self.assertEqual(hata.kod, "BAS501")
            self.assertIn("KAYIT", hata.mesaj)

    def test_eklenti_dosyasinda_hata_yakalanir(self):
        with tempfile.TemporaryDirectory() as k:
            self.proje_olustur(k, "patli", "raise ValueError('patladı')\n")
            _, hata = calistir("eklenti patli", kok=k)
            self.assertEqual(hata.kod, "BAS501")
            self.assertIn("yüklenemedi", hata.mesaj)


class Yardim(unittest.TestCase):
    def test_islev_aciklamasi(self):
        out, hata = calistir("yardim('sil')")
        self.assertIsNone(hata)
        self.assertIn("Listeden", out)

    def test_eklenti_listesi(self):
        out, _ = calistir("yardim('matematik')")
        self.assertIn("karekok", out)
        self.assertIn("pi", out)

    def test_bilinmeyen_ad(self):
        out, _ = calistir("yardim('yok_boyle_bir_sey')")
        self.assertIn("yok", out)

    def test_her_islevin_aciklamasi_var(self):
        from basit.cekirdek import KAYIT as C
        from basit.eklentiler import YERLESIK
        for ad, k in [("cekirdek", C)] + list(YERLESIK.items()):
            for isim in list(k.islevler) + list(k.sabitler):
                with self.subTest(eklenti=ad, islev=isim):
                    self.assertTrue(k.belgeler.get(isim), f"{isim} için açıklama yok")


if __name__ == "__main__":
    unittest.main()
