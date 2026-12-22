import contextlib
import io
import unittest

from basit.ayristirici import Ayristirici
from basit.hata import BasitHata
from basit.lexer import lexer
from basit.yorumlayici import Yorumlayici


def calistir(kaynak):
    cikti = io.StringIO()
    with contextlib.redirect_stdout(cikti):
        Yorumlayici().calistir(Ayristirici(lexer(kaynak)).program())
    return cikti.getvalue()


class Surum123(unittest.TestCase):
    def test_grafik(self):
        self.assertEqual(calistir(
            "eklenti grafik\nyaz(mesafe(0, 0, 3, 4), pik([[0, 0], [4, 0], [0, 3]]))"
        ), "5 6\n")
        self.assertEqual(calistir("eklenti grafik\nyaz(cizgi(2, 0, 2, 5))"), "x = 2\n")
        with self.assertRaises(BasitHata):
            calistir("eklenti grafik\npik([1, 2, 3])")

    def test_liste(self):
        self.assertEqual(calistir(
            "yaz(liste_map([1, 2], islev(x) -> x * 2), liste_bitir([1, 2], 0))"
        ), "[2, 4] []\n")

    def test_metin(self):
        self.assertEqual(calistir(
            "eklenti duzenli\nyaz(sadece_bitis('abc', 0), kelime_basliklari('istanbul ıhlamur'))"
        ), " İstanbul Ihlamur\n")
