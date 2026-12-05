"""Etkileşimli konsoldan IDE'ye geçiş testleri."""

import contextlib
import io
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from basit.cli import IDE_AC, main, repl


class IDEKomutu(unittest.TestCase):
    def test_repl_ide_yazinca_gui_icin_ozel_sonuc_doner(self):
        with mock.patch("builtins.input", side_effect=["ide"]), \
                mock.patch("basit.cli.guncelleme_kontrol"), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(repl(), IDE_AC)

    def test_buyuk_harfli_ide_komutu_da_taninir(self):
        with mock.patch("builtins.input", side_effect=["IDE"]), \
                mock.patch("basit.cli.guncelleme_kontrol"), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(repl(), IDE_AC)

    def test_main_repl_ile_gui_arasinda_gecis_yapar(self):
        with mock.patch("basit.cli.sys.argv", ["basit.py"]), \
                mock.patch("basit.cli.buyuk_yiginda_calistir", side_effect=[IDE_AC, 0]) as repl_call, \
                mock.patch("basit.cli._ideyi_ac", return_value=0) as ide_call:
            self.assertEqual(main(), 0)
        self.assertEqual(repl_call.call_count, 2)
        ide_call.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
