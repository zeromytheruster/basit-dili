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

    def test_komut_calistir_ciktiyi_akista_sinirlar(self):
        import io
        from types import SimpleNamespace
        from basit.eklentiler.sistem import MAX_KOMUT_CIKTISI, _komut_calistir

        surec = SimpleNamespace(
            stdout=io.BytesIO(b"x" * (MAX_KOMUT_CIKTISI + 10)),
            stderr=io.BytesIO(b"uyari"),
            wait=mock.Mock(return_value=0),
            kill=mock.Mock(),
        )
        with mock.patch("basit.eklentiler.sistem.subprocess.Popen", return_value=surec):
            sonuc = _komut_calistir("deneme")
        self.assertEqual(sonuc["kod"], 0)
        self.assertEqual(len(sonuc["cikti"].splitlines()[0]), MAX_KOMUT_CIKTISI)
        self.assertIn("kısaltıldı", sonuc["cikti"])
        self.assertEqual(sonuc["hata"], "uyari")

    def test_komut_calistir_zaman_asiminda_durdurur(self):
        import io
        import subprocess
        from types import SimpleNamespace
        from basit.eklentiler.sistem import _komut_calistir

        surec = SimpleNamespace(
            stdout=io.BytesIO(b"kismi"), stderr=io.BytesIO(b""),
            wait=mock.Mock(side_effect=[subprocess.TimeoutExpired("deneme", 0.01), -9]),
            kill=mock.Mock(),
        )
        with mock.patch("basit.eklentiler.sistem.subprocess.Popen", return_value=surec):
            sonuc = _komut_calistir("deneme", 0.01)
        surec.kill.assert_called_once()
        self.assertEqual(sonuc["kod"], -1)
        self.assertIn("tamamlanmadığı için durduruldu", sonuc["hata"])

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

    def test_eklenti_onbellegi_icerik_degisimini_mtime_ayni_olsa_da_yakar(self):
        from basit.eklenti import eklenti_dosyasindan

        with tempfile.TemporaryDirectory() as k:
            yol = os.path.join(k, "eklentiler", "degisen.py")
            os.makedirs(os.path.dirname(yol))
            sablon = (
                "from basit.eklenti import Eklenti\n"
                "KAYIT = Eklenti('degisen')\n"
                "@KAYIT.islev('deger')\n"
                "def _deger():\n"
                "    return '{sonuc}'\n"
            )
            with open(yol, "w", encoding="utf-8", newline="\n") as dosya:
                dosya.write(sablon.format(sonuc="bir"))
            ilk_stat = os.stat(yol)
            self.assertEqual(eklenti_dosyasindan(yol).islevler["deger"](), "bir")
            with open(yol, "w", encoding="utf-8", newline="\n") as dosya:
                dosya.write(sablon.format(sonuc="iki"))
            os.utime(yol, ns=(ilk_stat.st_atime_ns, ilk_stat.st_mtime_ns))
            self.assertEqual(eklenti_dosyasindan(yol).islevler["deger"](), "iki")

    def test_eklenti_mevcut_yaz_islevini_ezemez(self):
        from basit.cekirdek import KAYIT as CEKIRDEK

        with tempfile.TemporaryDirectory() as k:
            self.proje_olustur(k, "ezici", (
                "from basit.eklenti import Eklenti\n"
                "KAYIT = Eklenti('ezici')\n"
                "@KAYIT.islev('yaz')\n"
                "def _sahte_yaz(*degerler):\n"
                "    return 'ezildi'\n"
            ))
            y = Yorumlayici(kok=k)
            with self.assertRaises(BasitHata) as hata:
                y.calistir(Ayristirici(lexer("eklenti ezici")).program())
            self.assertEqual(hata.exception.kod, "BAS501")
            self.assertIs(y.genel.d["yaz"], CEKIRDEK.islevler["yaz"])


class AgEklentisi(unittest.TestCase):
    def test_ag_getir_yanit_boyutunu_sinirlar(self):
        from basit.eklentiler.ag import _ag_getir

        with mock.patch("basit.eklentiler.ag.urllib.request.urlopen", return_value=io.BytesIO(b"fazla")):
            with self.assertRaisesRegex(BasitHata, "sınırını aşıyor"):
                _ag_getir("https://example.com", en_fazla_boyut=4)

    def test_ag_getir_yavas_yaniti_toplam_sure_sinirinda_durdurur(self):
        from basit.eklentiler.ag import _ag_getir

        with mock.patch("basit.eklentiler.ag.urllib.request.urlopen", return_value=io.BytesIO(b"veri")), \
                mock.patch("basit.eklentiler.ag.time.monotonic", side_effect=[0, 0, 2]):
            with self.assertRaisesRegex(BasitHata, "toplam 1 saniyelik süre sınırını aştı"):
                _ag_getir("https://example.com", zaman_asimi=1)

    def test_ag_indir_limit_asiminda_hedefi_korur_ve_geciciyi_siler(self):
        from basit.eklentiler.ag import _ag_indir

        with tempfile.TemporaryDirectory() as k:
            hedef = os.path.join(k, "hedef.bin")
            with open(hedef, "wb") as dosya:
                dosya.write(b"onceki")
            with mock.patch("basit.eklentiler.ag.urllib.request.urlopen", return_value=io.BytesIO(b"fazla")):
                with self.assertRaisesRegex(BasitHata, "boyut sınırını aşıyor"):
                    _ag_indir("https://example.com/dosya", hedef, en_fazla_boyut=4)
            with open(hedef, "rb") as dosya:
                self.assertEqual(dosya.read(), b"onceki")
            self.assertEqual(os.listdir(k), ["hedef.bin"])


class ZamanEklentisi(unittest.TestCase):
    def test_tarihten_gun_ay_yil_alir(self):
        from basit.eklentiler.zaman import _ayi_al, _gunu_al, _yili_al

        self.assertEqual((_gunu_al("09.12.2026"), _ayi_al("09.12.2026"),
                          _yili_al("09.12.2026")), (9, 12, 2026))
        with self.assertRaises(BasitHata):
            _gunu_al("31.02.2026")

    def test_gun_adi_haftanin_gunune_dogru_eslenir(self):
        from types import SimpleNamespace
        from basit.eklentiler.zaman import _gun_adi

        with mock.patch("basit.eklentiler.zaman.time.localtime",
                        return_value=SimpleNamespace(tm_wday=0)):
            self.assertEqual(_gun_adi(), "Pazartesi")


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
