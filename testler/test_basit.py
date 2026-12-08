"""Basit dili testleri.

Çalıştırmak için proje klasöründe:
    python -m unittest discover -s testler -v
"""
import contextlib
import glob
import io
import json
import os
import sys
import unittest
from unittest import mock

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, KOK)

from basit.hata import BasitHata  # noqa: E402
from basit.lexer import lexer  # noqa: E402
from basit.ayristirici import Ayristirici  # noqa: E402
from basit.yorumlayici import Yorumlayici  # noqa: E402
from basit.cli import lint_calistir  # noqa: E402


def calistir(kaynak, girdi=None):
    """Kaynağı çalıştırır, ekran çıktısını ve (varsa) hatayı döndürür."""
    cikti = io.StringIO()
    hata = None
    cevaplar = iter(girdi or [])
    with mock.patch("builtins.input", lambda *a: next(cevaplar)), \
            contextlib.redirect_stdout(cikti):
        try:
            Yorumlayici().calistir(Ayristirici(lexer(kaynak)).program())
        except BasitHata as e:
            hata = e
    return cikti.getvalue(), hata


class Sayilar(unittest.TestCase):
    def test_temel_islemler(self):
        out, _ = calistir("yaz(2 + 3, 7 - 10, 4 * 5, 7 / 2, 8 / 2, 7 // 2, 7 % 2, 2 ** 8)")
        self.assertEqual(out, "5 -3 20 3.5 4 3 1 256\n")

    def test_oncelik(self):
        out, _ = calistir("yaz(2 + 3 * 4, (2 + 3) * 4, -2 ** 2)")
        self.assertEqual(out, "14 20 -4\n")

    def test_virgullu_girdi(self):
        # input taklit edildiği için soru metni ekrana basılmaz; yalnızca sonuç görünür
        out, _ = calistir("n = sayi(sor('Sayı: '))\nyaz(n * 2)", girdi=["4,5"])
        self.assertEqual(out, "9\n")


class Metinler(unittest.TestCase):
    def test_ara_deger(self):
        out, _ = calistir("isim = 'Ali'\nyaz('Merhaba {isim}! {1 + 1}')")
        self.assertEqual(out, "Merhaba Ali! 2\n")

    def test_turkce_buyuk_kucuk_harf(self):
        out, _ = calistir("yaz(buyuk_harf('istanbul'), kucuk_harf('IĞDIR'))")
        self.assertEqual(out, "İSTANBUL ığdır\n")

    def test_kacis_dizisi(self):
        out, _ = calistir("yaz('a\\tb')")
        self.assertEqual(out, "a\tb\n")

    def test_cok_satirli_metin_ifadesinde_hata_satiri(self):
        _, hata = calistir("yaz('''ilk satır\nikinci {bilinmeyen!}\nson satır''')")
        self.assertIsNotNone(hata)
        self.assertEqual(hata.satir, 2)


class Kosullar(unittest.TestCase):
    def test_eger_degilse_zinciri(self):
        kod = """
x = 25
eger x > 30
    yaz('a')
degilse eger x > 20
    yaz('b')
degilse
    yaz('c')
bitti
"""
        out, _ = calistir(kod)
        self.assertEqual(out, "b\n")

    def test_mantik_tembel(self):
        # sol taraf yanlış olunca sağ taraf (sıfıra bölme) çalışmamalı
        out, hata = calistir("n = 0\nyaz(n != 0 ve 10 / n > 2)")
        self.assertIsNone(hata)
        self.assertEqual(out, "yanlis\n")

    def test_bos_liste_yanlis(self):
        out, _ = calistir("eger []\n    yaz('dolu')\ndegilse\n    yaz('bos')\nbitti")
        self.assertEqual(out, "bos\n")


class Donguler(unittest.TestCase):
    def test_tekrar(self):
        out, _ = calistir("tekrar 2 kez\n    yaz('x')\nbitti")
        self.assertEqual(out, "x\nx\n")

    def test_iken_dur_devam(self):
        kod = """
i = 0
t = 0
iken dogru
    i += 1
    eger i % 2 == 0
        devam
    bitti
    eger i > 7
        dur
    bitti
    t += i
bitti
yaz(t)
"""
        out, _ = calistir(kod)
        self.assertEqual(out, "16\n")  # 1+3+5+7

    def test_her_sozluk_anahtarlari(self):
        out, _ = calistir("her k icinde {'a': 1, 'b': 2}\n    yaz(k)\nbitti")
        self.assertEqual(out, "a\nb\n")


class Islevler(unittest.TestCase):
    def test_varsayilan_parametre_onceki_parametreyi_gorur(self):
        kod = """
islev varsayilan(a=2, b=a + 3)
    dondur b
bitti
yaz(varsayilan(4), varsayilan())
"""
        out, hata = calistir(kod)
        self.assertIsNone(hata)
        self.assertEqual(out, "7 5\n")

    def test_ozyineleme(self):
        kod = """
islev fib(n)
    eger n < 2
        dondur n
    bitti
    dondur fib(n - 1) + fib(n - 2)
bitti
yaz(fib(15))
"""
        out, _ = calistir(kod)
        self.assertEqual(out, "610\n")

    def test_kapanis(self):
        kod = """
islev sayac_yap()
    c = 0
    islev artir()
        c += 1
        dondur c
    bitti
    dondur artir
bitti
s = sayac_yap()
s()
s()
yaz(s())
"""
        out, _ = calistir(kod)
        self.assertEqual(out, "3\n")

    def test_ust_duzey_islevler(self):
        kod = """
islev kare(x)
    dondur x * x
bitti
yaz(donustur(aralik(1, 4), kare), indirge(aralik(1, 5), islev_topla, 0))
"""
        # islev_topla tanımsız: hata beklenir (kapsam testi)
        out, hata = calistir(kod)
        self.assertIsNotNone(hata)
        self.assertEqual(hata.kod, "BAS201")

    def test_parametre_sayisi(self):
        out, hata = calistir("islev f(a)\n    dondur a\nbitti\nf(1, 2)")
        self.assertEqual(hata.kod, "BAS403")

    def test_yerel_kapsam(self):
        out, hata = calistir("islev f()\n    gecici = 5\nbitti\nf()\nyaz(gecici)")
        self.assertEqual(hata.kod, "BAS201")


class Veri(unittest.TestCase):
    def test_liste_paylasilir(self):
        out, _ = calistir("a = [1, 2]\nb = a\nekle(b, 3)\nyaz(a)")
        self.assertEqual(out, "[1, 2, 3]\n")

    def test_sozluk_islemleri(self):
        kod = "s = {'ad': 'Ali'}\ns['yas'] = 20\nsil(s, 'ad')\nyaz(s, al(s, 'boy', 0))"
        out, _ = calistir(kod)
        self.assertEqual(out, "{'yas': 20} 0\n")

    def test_dosya_islemleri(self):
        import tempfile
        with tempfile.TemporaryDirectory() as klasor:
            yol = os.path.join(klasor, "t.txt").replace("\\", "/")
            kod = (f"eklenti dosya\n"
                   f"dosya_yaz('{yol}', 'bir\\n')\n"
                   f"dosya_ekle('{yol}', 'iki\\n')\n"
                   f"yaz(bol(kirp(dosya_oku('{yol}')), '\\n'))")
            out, hata = calistir(kod)
            self.assertIsNone(hata)
            self.assertEqual(out, "['bir', 'iki']\n")


class Hatalar(unittest.TestCase):
    """Hata kodlarının doğru ve satır numarasıyla verildiğini denetler."""

    def assertHata(self, kaynak, kod, satir=None):
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                Yorumlayici().calistir(Ayristirici(lexer(kaynak)).program())
        except BasitHata as e:
            self.assertEqual(e.kod, kod, e.mesaj)
            if satir is not None:
                self.assertEqual(e.satir, satir)
            return
        self.fail(f"hata beklenirdi: {kod}")

    def test_bitti_eksik(self):
        self.assertHata("eger 1 < 2\n    yaz(1)\n", "BAS101", satir=1)

    def test_kapanmayan_metin(self):
        self.assertHata("yaz('açık\n", "BAS105", satir=1)

    def test_tanimsiz_isim(self):
        self.assertHata("yaz(bilinmeyen)", "BAS201")

    def test_indeks_siniri(self):
        self.assertHata("x = [1]\nyaz(x[5])", "BAS301", satir=2)

    def test_sifira_bolme(self):
        self.assertHata("yaz(1 / 0)", "BAS302")

    def test_tur_hatasi(self):
        self.assertHata("yaz('a' - 1)", "BAS401")

    def test_sayiya_cevrilemez(self):
        self.assertHata("yaz(sayi('abc'))", "BAS402")

    def test_kullanici_hatasi(self):
        self.assertHata("firlat('kendi hatam')", "BAS999")


class Lint(unittest.TestCase):
    def lint(self, kaynak):
        cikti = io.StringIO()
        with contextlib.redirect_stdout(cikti):
            kod = lint_calistir(kaynak)
        satirlar = [json.loads(s) for s in cikti.getvalue().splitlines() if s.strip()]
        return kod, satirlar

    def test_hatali_kod_json(self):
        kod, satirlar = self.lint("eger 1 < 2\n    yaz(1)\n")
        self.assertEqual(kod, 1)
        self.assertEqual(satirlar[0]["kod"], "BAS101")
        self.assertEqual(satirlar[0]["satir"], 1)

    def test_asiri_ic_ice_ifade_lint_prosesini_dusurmez(self):
        kaynak = "(" * 2000 + "1" + ")" * 2000
        kod, satirlar = self.lint(kaynak)
        self.assertEqual(kod, 1)
        self.assertEqual(satirlar[0]["kod"], "BAS601")

    def test_temiz_kod(self):
        kod, satirlar = self.lint("yaz('merhaba')\n")
        self.assertEqual((kod, satirlar), (0, []))

    def test_ornekler_sozdizimi_temiz(self):
        for yol in glob.glob(os.path.join(KOK, "ornekler", "*.basit")) + \
                   glob.glob(os.path.join(KOK, "taslak", "*.basit")):
            with self.subTest(dosya=os.path.basename(yol)):
                with open(yol, encoding="utf-8") as f:
                    kod, satirlar = self.lint(f.read())
                self.assertEqual(satirlar, [], yol)


if __name__ == "__main__":
    unittest.main()
