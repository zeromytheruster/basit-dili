"""Basit3D kaynak dosyalarını ana iş parçacığında çalıştıran başlatıcı."""
import sys

from basit import __version__
from basit.cli import dosya_calistir, lint_calistir

YARDIM = f"""Basit3D {__version__} — sahne çalıştırıcısı

  python basit3d.py oyun.basit3d         sahneyi ana iş parçacığında açar
  python basit3d.py --lint oyun.basit3d  sözdizimini denetler
  python basit3d.py --surum              sürümü gösterir

Pencere için: python -m pip install -r basit3d-gereksinimler.txt
"""


def main(argumanlar=None):
    argumanlar = sys.argv[1:] if argumanlar is None else list(argumanlar)
    if argumanlar in (["--yardim"], ["--help"], ["-h"]):
        print(YARDIM)
        return 0
    if argumanlar == ["--surum"]:
        print(f"Basit3D {__version__}")
        return 0
    if len(argumanlar) == 2 and argumanlar[0] == "--lint":
        if argumanlar[1] == "-":
            return lint_calistir(sys.stdin.read())
        try:
            with open(argumanlar[1], encoding="utf-8") as dosya:
                return lint_calistir(dosya.read())
        except OSError as hata:
            print(f"Dosya açılamadı: {hata}")
            return 1
    if len(argumanlar) != 1 or not argumanlar[0].casefold().endswith(".basit3d"):
        print(YARDIM)
        return 1
    # Panda3D pencere döngüsü platform uyumluluğu için ana iş parçacığında açılır.
    return dosya_calistir(argumanlar[0])


if __name__ == "__main__":
    sys.exit(main())
