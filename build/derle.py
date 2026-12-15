#!/usr/bin/env python3
"""
Basit'i Python'a ihtiyaç duymayan tek dosyalık bir çalıştırılabilir dosyaya
çevirir ve VS Code eklentisinin içindeki bin/ klasörüne koyar.

Kullanım (proje klasöründe):
    pip install pyinstaller -r basit3d-gereksinimler.txt
    python build/derle.py            dosyayı üretir, eklentiye koyar
    python build/derle.py --vsix     ayrıca kurulabilir .vsix paketi üretir (Node.js gerekir)
    python build/derle.py --kurulum  ayrıca Windows için tek tık kurulum (.exe) üretir (Inno Setup gerekir)

Her işletim sistemi kendi dosyasını ister: Windows'ta basit-win.exe,
macOS'ta basit-macos, Linux'ta basit-linux. Bu yüzden derleme, yapmak
istediğin sistemde yapılmalıdır.
"""
import os
import shutil
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BUILD = os.path.join(KOK, "build")
EKLENTI = os.path.join(KOK, "editor", "vscode")
EKLENTI_BIN = os.path.join(EKLENTI, "bin")
PANDA3D_LISANSI = os.path.join(KOK, "third_party_licenses", "Panda3D-LICENSE.txt")


def windows_mu():
    return sys.platform.startswith("win")


def hedef_dosya_adi():
    if windows_mu():
        return "basit-win.exe"
    if sys.platform == "darwin":
        return "basit-macos"
    return "basit-linux"


def derle():
    try:
        import PyInstaller  # noqa: F401
    except ImportError:
        print("PyInstaller bulunamadı. Önce şunu çalıştır: pip install pyinstaller")
        return None

    try:
        import panda3d  # noqa: F401
    except ImportError:
        print("Basit3D motoru bulunamadı. Önce şunu çalıştır: "
              "pip install -r basit3d-gereksinimler.txt")
        return None

    komut = [
        sys.executable, "-m", "PyInstaller",
        "--onefile", "--clean", "--noconfirm",
        "--name", "basit",
        "--paths", KOK,
        "--collect-all", "panda3d",
        "--collect-submodules", "direct.showbase",
        "--collect-submodules", "direct.interval",
        "--collect-submodules", "direct.task",
        "--add-data", PANDA3D_LISANSI + os.pathsep + "licenses",
        "--distpath", os.path.join(BUILD, "dist"),
        "--workpath", os.path.join(BUILD, "work"),
        "--specpath", BUILD,
        os.path.join(KOK, "basit.py"),
    ]
    subprocess.check_call(komut)
    uzanti = ".exe" if windows_mu() else ""
    return os.path.join(BUILD, "dist", "basit" + uzanti)


def ide_derle():
    """Windows Başlat menüsü için konsolsuz masaüstü IDE'si üretir."""
    if not windows_mu():
        return None
    komut = [
        sys.executable, "-m", "PyInstaller",
        "--onefile", "--windowed", "--clean", "--noconfirm",
        "--name", "basit-ide",
        "--paths", KOK,
        "--distpath", os.path.join(BUILD, "dist"),
        "--workpath", os.path.join(BUILD, "work-ide"),
        "--specpath", BUILD,
        os.path.join(KOK, "basit_ide.pyw"),
    ]
    subprocess.check_call(komut)
    return os.path.join(BUILD, "dist", "basit-ide.exe")


def eklentiye_kopyala(kaynak):
    os.makedirs(EKLENTI_BIN, exist_ok=True)
    shutil.copy2(PANDA3D_LISANSI, os.path.join(EKLENTI_BIN, "Panda3D-LICENSE.txt"))
    hedef = os.path.join(EKLENTI_BIN, hedef_dosya_adi())
    shutil.copy2(kaynak, hedef)
    os.chmod(hedef, 0o755)
    return hedef


def vsix_uret():
    npx = shutil.which("npx")
    if not npx:
        print("Node.js bulunamadı, .vsix üretilemedi. https://nodejs.org adresinden kur.")
        return None
    cikti = os.path.join(BUILD, "basit-dili.vsix")
    subprocess.check_call(
        [npx, "--yes", "@vscode/vsce", "package",
         "--allow-missing-repository", "--skip-license", "-o", cikti],
        cwd=EKLENTI,
    )
    return cikti


def iscc_bul():
    yol = shutil.which("ISCC")
    if yol:
        return yol
    adaylar = [
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "Inno Setup 6", "ISCC.exe"),
        os.path.join(os.environ.get("ProgramFiles(x86)", ""), "Inno Setup 6", "ISCC.exe"),
        os.path.join(os.environ.get("ProgramFiles", ""), "Inno Setup 6", "ISCC.exe"),
    ]
    for aday in adaylar:
        if aday and os.path.isfile(aday):
            return aday
    return None


def kurulum_uret():
    if not windows_mu():
        print("Inno Setup kurulumu yalnızca Windows'ta üretilebilir.")
        return None
    iscc = iscc_bul()
    if not iscc:
        print("Inno Setup 6 (ISCC.exe) bulunamadı. Kurmak için: winget install JRSoftware.InnoSetup")
        return None
    iss = os.path.join(BUILD, "kurulum.iss")
    subprocess.check_call([iscc, iss], cwd=BUILD)
    return os.path.join(BUILD, "basit-kurulum.exe")


def main(argv):
    kaynak = derle()
    if kaynak is None:
        return 1
    hedef = eklentiye_kopyala(kaynak)
    print(f"Hazır: {hedef}")
    if windows_mu():
        print(f"Basit IDE: {ide_derle()}")
    if "--vsix" in argv or "--kurulum" in argv:
        paket = vsix_uret()
        if paket:
            print(f"VS Code paketi: {paket}")
    if "--kurulum" in argv:
        kurulum = kurulum_uret()
        if kurulum:
            print(f"Kurulum dosyası: {kurulum}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
