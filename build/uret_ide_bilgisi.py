"""Çekirdek ve eklentilerin yardım bilgilerini VS Code için üretir."""
import inspect
import json
import sys
from pathlib import Path

kok = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(kok))

from basit.koleksiyon import KAYIT
from basit.eklentiler.zaman import KAYIT as ZAMAN

bilgi = {}
for kayit, adlar, ek in (
    (KAYIT, KAYIT.islevler, ""),
    (ZAMAN, ("tarih_ekle", "tarih_farki", "artik_yil_mi"), " (zaman)"),
):
    for ad in adlar:
        imza = f"{ad}{inspect.signature(kayit.islevler[ad])}{ek}"
        bilgi[ad] = [imza, kayit.belgeler[ad]]
hedef = kok / "editor" / "vscode" / "src" / "yeni_islevler.json"
hedef.write_text(json.dumps(bilgi, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
