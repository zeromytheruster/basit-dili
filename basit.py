#!/usr/bin/env python3
"""
Basit - Türkçe programlama dili (dosya uzantısı: .basit)

Kullanım:
    python basit.py program.basit     programı çalıştırır
    python basit.py                   etkileşimli mod
    python basit.py --lint -          stdin'den sözdizimi denetler (editörler için)
"""
import os
import sys

from basit.cli import main

if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:
        # çıktı bir komuta (ör. head) bağlıyken kapatıldıysa sessizce çık
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        sys.exit(0)
