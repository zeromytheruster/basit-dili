"""Güncelleme indirme ve kurulum akışı testleri (ağ veya gerçek kurulum çalıştırmaz)."""
import io
import hashlib
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from basit.guncelle import _kurulum_indir, _kurulum_yardimcisi, _surum_demeti, _yardimci_komutu
from basit.degerler import esit
from basit.eklentiler.duzenli import _desen_degistir
from basit.hata import BasitHata


class Guncelleme(unittest.TestCase):
    def test_hotfix_surumu_onceki_yamadan_yeni_sayilir(self):
        self.assertGreater(_surum_demeti("1.1.9.1"), _surum_demeti("1.1.9"))
        self.assertGreater(_surum_demeti("1.2.1"), _surum_demeti("1.2.0"))

    def test_indirme_boyutu_dogrulanip_hedefe_tasinir(self):
        with tempfile.TemporaryDirectory() as klasor:
            hedef = os.path.join(klasor, "kurulum.exe")
            veri = b"MZinstaller"
            ozet = "sha256:" + hashlib.sha256(veri).hexdigest()
            with mock.patch("basit.guncelle.urllib.request.urlopen", return_value=io.BytesIO(b"MZinstaller")):
                self.assertEqual(_kurulum_indir(
                    "https://github.com/zeromytheruster/basit-dili/releases/download/v1.2.1/basit-kurulum.exe",
                    hedef, len(veri), ozet,
                ), len(veri))
            with open(hedef, "rb") as dosya:
                self.assertEqual(dosya.read(), veri)
            self.assertFalse(os.path.exists(hedef + ".indiriliyor"))

    def test_boyut_uyusmazliginda_kismi_dosya_temizlenir(self):
        with tempfile.TemporaryDirectory() as klasor:
            hedef = os.path.join(klasor, "kurulum.exe")
            with mock.patch("basit.guncelle.urllib.request.urlopen", return_value=io.BytesIO(b"MZbad")):
                with self.assertRaisesRegex(OSError, "boyutu doğrulanamadı"):
                    _kurulum_indir(
                        "https://github.com/zeromytheruster/basit-dili/releases/download/v1.2.1/basit-kurulum.exe",
                        hedef, 10, "sha256:" + hashlib.sha256(b"MZbad!").hexdigest(),
                    )
            self.assertFalse(os.path.exists(hedef))
            self.assertFalse(os.path.exists(hedef + ".indiriliyor"))

    def test_bos_indirme_kabul_edilmez(self):
        with tempfile.TemporaryDirectory() as klasor:
            hedef = os.path.join(klasor, "kurulum.exe")
            with mock.patch("basit.guncelle.urllib.request.urlopen", return_value=io.BytesIO(b"")):
                with self.assertRaisesRegex(OSError, "boş"):
                    _kurulum_indir(
                        "https://github.com/zeromytheruster/basit-dili/releases/download/v1.2.1/basit-kurulum.exe",
                        hedef, 1, "sha256:" + "0" * 64,
                    )

    def test_html_hata_sayfasi_kurulum_diye_kaydedilmez(self):
        with tempfile.TemporaryDirectory() as klasor:
            hedef = os.path.join(klasor, "kurulum.exe")
            veri = b"<html>404</html>"
            with mock.patch("basit.guncelle.urllib.request.urlopen", return_value=io.BytesIO(veri)):
                with self.assertRaisesRegex(OSError, "geçerli bir Windows"):
                    _kurulum_indir(
                        "https://github.com/zeromytheruster/basit-dili/releases/download/v1.2.1/basit-kurulum.exe",
                        hedef, len(veri), "sha256:" + hashlib.sha256(veri).hexdigest(),
                    )
            self.assertFalse(os.path.exists(hedef + ".indiriliyor"))

    def test_sha256_uyusmazsa_mevcut_kurulum_dosyasi_korunur(self):
        with tempfile.TemporaryDirectory() as klasor:
            hedef = os.path.join(klasor, "kurulum.exe")
            with open(hedef, "wb") as dosya:
                dosya.write(b"MZonceki")
            veri = b"MZdegistirilmis"
            with mock.patch("basit.guncelle.urllib.request.urlopen", return_value=io.BytesIO(veri)):
                with self.assertRaisesRegex(OSError, "SHA-256"):
                    _kurulum_indir(
                        "https://github.com/zeromytheruster/basit-dili/releases/download/v1.2.1/basit-kurulum.exe",
                        hedef, len(veri), "sha256:" + "0" * 64,
                    )
            with open(hedef, "rb") as dosya:
                self.assertEqual(dosya.read(), b"MZonceki")

    def test_tahmin_edilebilir_eski_gecici_dosya_kullanilmaz(self):
        with tempfile.TemporaryDirectory() as klasor:
            hedef = os.path.join(klasor, "kurulum.exe")
            eski_gecici = hedef + ".indiriliyor"
            with open(eski_gecici, "wb") as dosya:
                dosya.write(b"dokunma")
            veri = b"MZinstaller"
            with mock.patch("basit.guncelle.urllib.request.urlopen", return_value=io.BytesIO(veri)):
                _kurulum_indir(
                    "https://github.com/zeromytheruster/basit-dili/releases/download/v1.2.1/basit-kurulum.exe",
                    hedef, len(veri), "sha256:" + hashlib.sha256(veri).hexdigest(),
                )
            with open(eski_gecici, "rb") as dosya:
                self.assertEqual(dosya.read(), b"dokunma")
            with open(hedef, "rb") as dosya:
                self.assertEqual(dosya.read(), veri)

    def test_resmi_github_disindaki_indirme_adresi_reddedilir(self):
        with tempfile.TemporaryDirectory() as klasor:
            with self.assertRaisesRegex(OSError, "resmi GitHub"):
                _kurulum_indir(
                    "https://github.com.evil.invalid/zeromytheruster/basit-dili/releases/download/v1.2.1/setup.exe",
                    os.path.join(klasor, "kurulum.exe"), 11, "sha256:" + "0" * 64,
                )

    def test_windows_yardimci_argumanlari_parent_pid_ve_kurulumu_tasir(self):
        with mock.patch("basit.guncelle.sys.frozen", True, create=True), \
                mock.patch("basit.guncelle.shutil.copy2") as copy:
            _, komut, yardimci = _yardimci_komutu(123, "setup.exe", "setup.log")
        self.assertEqual(komut[1:], ["--_kurulum_yardimcisi", "123", "setup.exe", "setup.log"])
        self.assertEqual(yardimci, komut[0])
        copy.assert_called_once_with(sys.executable, yardimci)

    def test_yardimci_sessiz_kurulum_icin_bekleme_ve_gunluk_kullanir(self):
        import ctypes
        from types import SimpleNamespace

        kernel32 = SimpleNamespace(
            OpenProcess=mock.Mock(return_value=123),
            WaitForSingleObject=mock.Mock(return_value=0),
            CloseHandle=mock.Mock(return_value=True),
        )
        kurucu = mock.Mock()
        kurucu.wait.return_value = 0
        with tempfile.TemporaryDirectory() as klasor:
            gunluk = os.path.join(klasor, "Basit", "guncelleme.log")
            with mock.patch.object(ctypes, "WinDLL", return_value=kernel32, create=True), \
                    mock.patch("basit.guncelle.subprocess.Popen", return_value=kurucu) as popen:
                self.assertEqual(_kurulum_yardimcisi(456, "setup.exe", gunluk), 0)
            self.assertEqual(kernel32.WaitForSingleObject.call_args.args, (123, 0xFFFFFFFF))
            args, secenekler = popen.call_args
            self.assertEqual(args[0][0], "setup.exe")
            self.assertIn("/VERYSILENT", args[0])
            self.assertIn("/SUPPRESSMSGBOXES", args[0])
            self.assertIn("/CLOSEAPPLICATIONS", args[0])
            self.assertIn(f"/LOG={gunluk}", args[0])
            self.assertEqual(secenekler["creationflags"], 0x00000008 | 0x00000200)

    def test_ic_ice_listelerde_mantik_ve_sayi_ayri_tutulur(self):
        self.assertFalse(esit([True], [1]))
        self.assertFalse(esit({"x": [True]}, {"x": [1]}))
        self.assertTrue(esit({"x": [1, "a"]}, {"x": [1, "a"]}))
        self.assertFalse(esit({True: "x"}, {1: "x"}))

    def test_kendi_icine_donen_veri_guvenle_karsilastirilir(self):
        a, b = [], []
        a.append(a)
        b.append(b)
        self.assertTrue(esit(a, b))
        a_sozluk, b_sozluk = {}, {}
        a_sozluk["self"] = a_sozluk
        b_sozluk["self"] = b_sozluk
        self.assertTrue(esit(a_sozluk, b_sozluk))

    def test_regex_degistirme_hatasi_dil_hatasi_olarak_doner(self):
        with self.assertRaises(BasitHata) as hata:
            _desen_degistir("(a)", r"\2", "a")
        self.assertEqual(hata.exception.kod, "BAS401")


if __name__ == "__main__":
    unittest.main()
