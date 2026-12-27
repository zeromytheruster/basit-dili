import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path

from basit import __version__
from basit.ayristirici import Ayristirici
from basit.hata import BasitHata
from basit.lexer import lexer
from basit.yorumlayici import Yorumlayici


def calistir(kod):
    cikti = io.StringIO()
    with contextlib.redirect_stdout(cikti):
        Yorumlayici().calistir(Ayristirici(lexer(kod)).program())
    return cikti.getvalue()


class Surum124(unittest.TestCase):
    def test_surum_ve_editor_bilgileri_eslesiyor(self):
        self.assertEqual(__version__, "1.2.4")
        kok = Path(__file__).resolve().parents[1]
        with (kok / "editor/vscode/src/yeni_islevler.json").open(encoding="utf-8") as dosya:
            editor_islevleri = json.load(dosya)
        from basit.cekirdek import KAYIT
        from basit.eklentiler import YERLESIK
        for ad in editor_islevleri:
            with self.subTest(islev=ad):
                self.assertTrue(ad in KAYIT.islevler or
                                any(ad in e.islevler for e in YERLESIK.values()))

    def test_ice_aktarma_hatasi_kaynak_ve_tekrar(self):
        with tempfile.TemporaryDirectory() as klasor:
            yol = Path(klasor) / "yardimci.basit"
            yol.write_text("yaz(tanimlanmamis)", encoding="utf-8")
            y = Yorumlayici(kok=klasor)
            program = Ayristirici(lexer("ice_aktar 'yardimci.basit'")).program()
            with self.assertRaises(BasitHata) as hata:
                y.calistir(program)
            self.assertTrue(os.path.samefile(hata.exception.kaynak_yolu, yol))
            self.assertNotIn(str(yol.resolve()), y.ice_aktarilanlar)
            yol.write_text("x = 42", encoding="utf-8")
            y.calistir(program)
            self.assertEqual(y.genel.bul("x"), 42)

    def test_liste(self):
        self.assertEqual(calistir(
            "yaz(liste_duz([[1, 2], [3]]), liste_parcala([1, 2, 3], 2), "
            "liste_say([dogru, 1, dogru], dogru), "
            "liste_bul([1, 4], islev(x) -> x > 2), "
            "liste_esle([1], ['a']))"
        ), "[1, 2, 3] [[1, 2], [3]] 2 4 [[1, 'a']]\n")

    def test_siralama(self):
        self.assertEqual(calistir(
            "yaz(liste_sirala_ile([3, 1, 2], islev(x) -> -x))"
        ), "[3, 2, 1]\n")

    def test_sozluk(self):
        self.assertEqual(calistir(
            "s = sozluk_birlestir({'a': 1}, {'a': 2, 'b': 3})\n"
            "yaz(sozluk_filtrele(s, islev(k, v) -> v > 2), sozluk_oge({'x': 1}))"
        ), "{'b': 3} [['x', 1]]\n")

    def test_metin(self):
        self.assertEqual(calistir(
            "yaz(metin_tekrarla('a', 3), metin_sol_doldur('7', 3, '0'), "
            "metin_sag_doldur('a', 3, '.'), metin_satirlar('a\\r\\nb'))"
        ), "aaa 007 a.. ['a', 'b']\n")

    def test_tarih(self):
        self.assertEqual(calistir(
            "eklenti zaman\n"
            "yaz(tarih_ekle('28.02.2024', 1), tarih_farki('28.02.2024', '01.03.2024'), "
            "artik_yil_mi(1900), artik_yil_mi(2000))"
        ), "29.02.2024 2 yanlis dogru\n")

    def test_gecersiz_degerler(self):
        for kod in ("liste_uzat([1], 2.5)", "liste_basla([1], dogru)",
                    "liste_kes([1], 'x')", "liste_parcala([1], 0)",
                    "liste_esle([1], [])", "metin_sol_doldur('a', 3, '')",
                    "eklenti zaman\ntarih_ekle('31.02.2024', 1)"):
            with self.subTest(kod=kod):
                with self.assertRaises(BasitHata):
                    calistir(kod)
