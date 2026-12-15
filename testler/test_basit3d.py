"""Basit3D sahne API'sinin motor gerektirmeyen testleri."""
import contextlib
import io
import os
import sys
import unittest
from unittest import mock

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, KOK)

from basit.ayristirici import Ayristirici  # noqa: E402
from basit.eklenti import aktif_yorumlayici  # noqa: E402
from basit.eklentiler import basit3d  # noqa: E402
from basit.hata import BasitHata  # noqa: E402
from basit.lexer import lexer  # noqa: E402
from basit.yorumlayici import Yorumlayici  # noqa: E402


def calistir(kaynak):
    with contextlib.redirect_stdout(io.StringIO()):
        yorumlayici = Yorumlayici()
        yorumlayici.calistir(Ayristirici(lexer(kaynak)).program())
        return yorumlayici


class Basit3DTestleri(unittest.TestCase):
    def setUp(self):
        basit3d._sahne()

    def test_dil_programi_ile_sahne_ve_3b_hesap(self):
        y = calistir(
            "eklenti basit3d\n"
            "sahne('Test sahnesi', 800, 600, '#123456')\n"
            "kutu('oyuncu', 1, 2, 3, 'mavi', 1, 2, 1)\n"
            "kure('top', 0, 0, 2, 'turuncu', 0.5)\n"
            "konum('top', 3, 4, 0)\n"
            "donus('oyuncu', 0, 0, 90)\n"
            "olcek('oyuncu', 2)\n"
            "animasyon('top', 'konum', 4, 4, 0, 2)\n"
            "uzaklik = mesafe3(0, 0, 0, 3, 4, 0)\n"
        )
        self.assertEqual(y.genel.bul("uzaklik"), 5)
        self.assertEqual(basit3d._SAHNE["baslik"], "Test sahnesi")
        self.assertEqual(basit3d._SAHNE["varliklar"]["oyuncu"]["olcek"], [2, 2, 2])
        self.assertEqual(basit3d._SAHNE["varliklar"]["top"]["konum"], [3, 4, 0])
        self.assertEqual(len(basit3d._SAHNE["animasyonlar"]), 1)

    def test_ilk_sahne_ornegi_sozdizimi(self):
        yol = os.path.join(KOK, "ornekler", "basit3d_ilk_sahne.basit3d")
        with open(yol, encoding="utf-8") as dosya:
            program = Ayristirici(lexer(dosya.read())).program()
        self.assertTrue(program)

    def test_gecersiz_renk_ve_olcek_reddedilir(self):
        with self.assertRaisesRegex(BasitHata, "Bilinmeyen renk"):
            calistir("eklenti basit3d\nkutu('k', 0, 0, 0, 'fuşya')")
        with self.assertRaisesRegex(BasitHata, "Ölçek sıfırdan büyük"):
            calistir("eklenti basit3d\nkutu('k')\nolcek('k', 0)")

    def test_ayni_ad_ve_olmayan_nesne_hata_verir(self):
        with self.assertRaisesRegex(BasitHata, "zaten var"):
            calistir("eklenti basit3d\nkutu('k')\nkure('k')")
        with self.assertRaisesRegex(BasitHata, "bulunamadı"):
            calistir("eklenti basit3d\nkonum('yok', 0, 0, 0)")

    def test_oynat_sahne_verisini_motor_fonksiyonuna_aktarir(self):
        calistir("eklenti basit3d\nsahne('Pencere')\nkutu('k')")
        with mock.patch("basit.basit3d_motor.sahneyi_goster") as goster:
            basit3d._oynat()
        goster.assert_called_once_with(basit3d._SAHNE)

    def test_basit3d_cli_dosyayi_ana_is_parcaciginda_acar(self):
        from basit import cli

        with mock.patch.object(sys, "argv", ["basit", "oyun.basit3d"]), \
                mock.patch.object(cli, "dosya_calistir", return_value=0) as calistir_dosya:
            self.assertEqual(cli.main(), 0)
        calistir_dosya.assert_called_once_with("oyun.basit3d")

    def test_eklentinin_tum_islevleri_belgeli(self):
        for ad in basit3d.KAYIT.islevler:
            with self.subTest(islev=ad):
                self.assertTrue(basit3d.KAYIT.belgeler.get(ad))


if __name__ == "__main__":
    unittest.main()
