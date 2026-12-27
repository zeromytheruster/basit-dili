"""Komut satırı: dosya çalıştırma, etkileşimli mod ve --lint."""

import os
import sys
import threading

from basit import __version__
from basit.hata import BasitHata
from basit.lexer import lexer
from basit.ayristirici import Ayristirici
from basit.yorumlayici import Yorumlayici
from basit.degerler import goster
from basit.yardim import KONULAR, yardim_yazdir
from basit.guncelle import (
    GUNCELLEME_BASLADI,
    _kurulum_yardimcisi,
    guncelle,
    guncelleme_kontrol,
)

IDE_AC = 86  # REPL'den çıkıp IDE'yi ana iş parçacığında açma isteği


def dosya_calistir(yol):
    guncelleme_kontrol()
    try:
        with open(yol, encoding="utf-8") as f:
            kaynak = f.read()
    except OSError as e:
        print(f"Dosya açılamadı: {e}")
        return 1
    satirlar = kaynak.split("\n")
    try:
        program = Ayristirici(lexer(kaynak)).program()
        Yorumlayici(kok=os.path.dirname(os.path.abspath(yol))).calistir(program)
        return 0
    except BasitHata as e:
        print(f"\nHata (satır {e.satir}, {e.kod}): {e.mesaj}")
        if e.kaynak_yolu:
            print(f"  Dosya: {e.kaynak_yolu}")
            if e.kaynak_satiri is not None:
                print(f"  {e.satir} | {e.kaynak_satiri}")
        elif e.satir and 1 <= e.satir <= len(satirlar):
            print(f"  {e.satir} | {satirlar[e.satir - 1].strip()}")
        return 1
    except RecursionError:
        print("\nHata: Çok derin özyineleme (sonsuz özyineleme olabilir)")
        return 1
    except KeyboardInterrupt:
        print("\nDurduruldu.")
        return 130
    except BrokenPipeError:
        # çıktı bir komuta (ör. head) bağlıyken kapatılırsa sessizce çık
        return 0


def repl():
    print(f"Basit {__version__} - etkileşimli mod. Çıkış: cik  ·  IDE: ide")
    guncelleme_kontrol()
    y = Yorumlayici(kok=os.getcwd())
    while True:
        try:
            kod = input("basit> ")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if kod.strip() in ("cik", "çık"):
            return 0
        if kod.strip().casefold() in ("ide", "duzenleyici", "düzenleyici", "editor", "editör"):
            return IDE_AC
        if kod.strip() == "yardim":
            yardim_yazdir()
            continue
        if kod.strip().startswith("yardim "):
            yardim_yazdir(kod.strip().split(None, 1)[1])
            continue
        if kod.strip() in ("guncelle", "güncelle", "basit --guncelle"):
            if guncelle() == GUNCELLEME_BASLADI:
                return 0
            continue
        if not kod.strip():
            continue
        program = None
        while True:
            try:
                program = Ayristirici(lexer(kod)).program()
                break
            except BasitHata as e:
                if "'bitti' ile kapatılmadı" in e.mesaj:
                    try:
                        kod += "\n" + input("  ... ")
                    except (EOFError, KeyboardInterrupt):
                        print()
                        break
                else:
                    print(f"Hata: {e.mesaj}")
                    break
            except RecursionError:
                print("Hata (BAS601): İfade çok fazla iç içe; parantez ve blok derinliğini azalt.")
                break
        if program is None:
            continue
        try:
            if len(program) == 1 and program[0][0] == "ifade":
                v = y.hesapla(program[0][2], y.genel)
                if v is not None:
                    print(goster(v, True))
            else:
                y.calistir(program)
        except BasitHata as e:
            print(f"Hata: {e.mesaj}")
        except RecursionError:
            print("Hata: Çok derin özyineleme")


YARDIM = f"""Basit {__version__} - Türkçe programlama dili

  basit program.basit       programı çalıştırır
  python basit3d.py program.basit3d   3B sahne programını çalıştırır
  basit                     etkileşimli konsolu açar
  basit --yardim            kapsamlı yardım sayfası
  basit --surum             sürümü gösterir
  basit --guncelle          güncellemeleri denetler
  basit --ide               Basit IDE'yi açar
  basit --lint dosya.basit  sözdizimini denetler

Yardım başlıkları: {', '.join(KONULAR)}
Dil içinden yardim() veya yardim('islev_adi') yazabilirsin.
Etkileşimli modda ide yazarak editörü açabilir, kapatınca konsola dönebilirsin.
"""


def buyuk_yiginda_calistir(hedef):
    sonuc = [0]
    sys.setrecursionlimit(60000)
    try:
        threading.stack_size(256 * 1024 * 1024)
    except (ValueError, RuntimeError):
        pass
    th = threading.Thread(target=lambda: sonuc.__setitem__(0, hedef()))
    th.start()
    th.join()
    return sonuc[0]


def lint_calistir(kaynak):
    """Editörler için: sözdizimi hatasını JSON satırı olarak yazar.
    Hata yoksa hiçbir şey yazmaz. Çıkış kodu: hata varsa 1, yoksa 0."""
    import json
    try:
        Ayristirici(lexer(kaynak)).program()
    except BasitHata as e:
        print(json.dumps({"satir": e.satir or 1, "kod": e.kod, "mesaj": e.mesaj},
                         ensure_ascii=False))
        return 1
    except RecursionError:
        print(json.dumps({
            "satir": 1,
            "kod": "BAS601",
            "mesaj": "İfade çok fazla iç içe; parantez ve blok derinliğini azalt.",
        }, ensure_ascii=False))
        return 1
    return 0


def _ideyi_ac():
    try:
        from basit.ide import IDE
        return IDE().baslat()
    except Exception as hata:
        print(f"Basit IDE açılamadı: {hata}")
        print("Masaüstü arayüzü için Python'un Tk desteği gerekir.")
        return 1


def main():
    args = sys.argv[1:]
    if len(args) == 4 and args[0] == "--_kurulum_yardimcisi":
        yardimci = sys.executable if getattr(sys, "frozen", False) else None
        return _kurulum_yardimcisi(args[1], args[2], args[3], yardimci)
    if len(args) == 2 and args[0] == "--lint":
        if args[1] == "-":
            kaynak = sys.stdin.read()
        else:
            try:
                with open(args[1], encoding="utf-8") as f:
                    kaynak = f.read()
            except OSError as e:
                print(f"Dosya açılamadı: {e}")
                return 1
        return lint_calistir(kaynak)
    if len(args) == 2 and args[0] in ("--yardim", "--help"):
        yardim_yazdir(args[1])
        return 0
    if args and args[0] in ("yardim", "yardım"):
        yardim_yazdir(args[1] if len(args) > 1 else None)
        return 0
    if args and args[0] in ("--yardim", "-h", "--help"):
        yardim_yazdir()
        return 0
    ide_komutlari = ("--ide", "--duzenleyici", "--editor", "ide", "duzenleyici",
                     "düzenleyici", "editor", "editör")
    if len(args) == 1 and args[0].casefold() in ide_komutlari:
        return _ideyi_ac()
    if args and args[0] in ("--surum", "-v", "--version"):
        print(f"Basit {__version__}")
        return 0
    if args and args[0] in ("--guncelle", "--update"):
        sonuc = guncelle()
        return 0 if sonuc == GUNCELLEME_BASLADI else sonuc
    if not args:
        while True:
            sonuc = buyuk_yiginda_calistir(repl)
            if sonuc != IDE_AC:
                return sonuc
            _ideyi_ac()
    if len(args) == 1 and args[0].casefold().endswith(".basit3d"):
        # Panda3D penceresi ana iş parçacığında başlatılmalıdır.
        return dosya_calistir(args[0])
    if len(args) == 1 and args[0].endswith(".basit"):
        return buyuk_yiginda_calistir(lambda: dosya_calistir(args[0]))
    print(YARDIM)
    return 1


if __name__ == "__main__":
    sys.exit(main())
