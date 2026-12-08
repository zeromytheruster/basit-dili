"""Otomatik sürüm kontrolü ve GitHub Releases üzerinden güncelleme."""

import hashlib
import hmac
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
import urllib.error
import urllib.parse
import urllib.request

from basit import __version__

# GitHub deponu oluşturduktan sonra burayı "kullanici_adi/depo_adi" olarak güncelle:
GITHUB_DEPO = "zeromytheruster/basit-dili"
ONBELLEK_SURESI = 60 * 60  # 1 saat (saniye)
GUNCELLEME_BASLADI = 10  # REPL'e güncelleme için kapanması gerektiğini bildirir
MAX_KURULUM_BOYUTU = 512 * 1024 * 1024
MAX_KURULUM_INDIRME_SURESI = 30 * 60


def _surum_demeti(s):
    parcalar = []
    for p in str(s).lstrip("vV").split("."):
        rakam = "".join(c for c in p if c.isdigit())
        parcalar.append(int(rakam) if rakam else 0)
    return tuple(parcalar)


def _onbellek_yolu():
    kok = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    return os.path.join(kok, "Basit", "guncelleme.json")


def _son_surumu_al(zaman_asimi=1.5):
    if not GITHUB_DEPO or GITHUB_DEPO == "XXXX/XXXXX":
        return None
    url = f"https://api.github.com/repos/{GITHUB_DEPO}/releases/latest"
    istek = urllib.request.Request(
        url,
        headers={"Accept": "application/vnd.github+json", "User-Agent": f"Basit/{__version__}"},
    )
    with urllib.request.urlopen(istek, timeout=zaman_asimi) as yanit:
        return json.loads(yanit.read().decode("utf-8"))


def _onbellekten_oku():
    yol = _onbellek_yolu()
    try:
        with open(yol, encoding="utf-8") as f:
            veri = json.load(f)
        if time.time() - veri.get("zaman", 0) < ONBELLEK_SURESI:
            return veri.get("surum")
    except (OSError, ValueError, TypeError):
        pass
    return None


def _onbellege_yaz(surum):
    yol = _onbellek_yolu()
    try:
        os.makedirs(os.path.dirname(yol), exist_ok=True)
        with open(yol, "w", encoding="utf-8") as f:
            json.dump({"zaman": time.time(), "surum": surum}, f)
    except OSError:
        pass


def _kurulum_gunluk_yolu(surum):
    kok = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    return os.path.join(kok, "Basit", f"guncelleme-{surum}.log")


def _kurulum_indir(url, hedef, beklenen_boyut, beklenen_sha256):
    """GitHub kurulum varlığını boyut ve SHA-256 ile doğrulayıp atomik taşır."""
    parca = urllib.parse.urlsplit(url)
    beklenen_yol = f"/{GITHUB_DEPO}/releases/download/"
    if (parca.scheme != "https" or parca.hostname != "github.com"
            or parca.username or parca.password or not parca.path.startswith(beklenen_yol)):
        raise OSError("Güncelleme bağlantısı resmi GitHub Release adresi değil.")
    if (not isinstance(beklenen_boyut, int) or isinstance(beklenen_boyut, bool)
            or beklenen_boyut <= 0 or beklenen_boyut > MAX_KURULUM_BOYUTU):
        raise OSError("Kurulum dosyasının boyutu geçersiz veya güvenli sınırı aşıyor.")
    if (not isinstance(beklenen_sha256, str)
            or not re.fullmatch(r"sha256:[0-9a-fA-F]{64}", beklenen_sha256)):
        raise OSError("GitHub varlığı için geçerli SHA-256 özeti bulunamadı.")

    hedef = os.path.abspath(hedef)
    hedef_klasoru = os.path.dirname(hedef)
    fd, gecici = tempfile.mkstemp(prefix=".basit-kurulum-", suffix=".indiriliyor", dir=hedef_klasoru)
    try:
        toplam = 0
        ozet = hashlib.sha256()
        son_zaman = time.monotonic() + MAX_KURULUM_INDIRME_SURESI
        with os.fdopen(fd, "wb") as dosya, urllib.request.urlopen(url, timeout=60) as yanit:
            while True:
                if time.monotonic() >= son_zaman:
                    raise OSError("Kurulum indirmesi 30 dakika içinde tamamlanmadı.")
                parca_veri = yanit.read(1024 * 1024)
                if not parca_veri:
                    break
                toplam += len(parca_veri)
                if toplam > MAX_KURULUM_BOYUTU or toplam > beklenen_boyut:
                    raise OSError("İndirilen kurulum dosyası beklenen boyutu aşıyor.")
                dosya.write(parca_veri)
                ozet.update(parca_veri)
        if toplam == 0:
            raise OSError("İndirilen kurulum dosyası boş.")
        if toplam != beklenen_boyut:
            raise OSError(
                f"İndirilen dosyanın boyutu doğrulanamadı ({toplam}/{beklenen_boyut} bayt)."
            )
        beklenen_ozet = beklenen_sha256.split(":", 1)[1].lower()
        if not hmac.compare_digest(ozet.hexdigest(), beklenen_ozet):
            raise OSError("İndirilen kurulum dosyasının SHA-256 özeti uyuşmuyor.")
        with open(gecici, "rb") as dosya:
            if dosya.read(2) != b"MZ":
                raise OSError("İndirilen dosya geçerli bir Windows kurulum dosyası değil.")
        os.replace(gecici, hedef)
        return toplam
    except Exception:
        try:
            os.close(fd)
        except OSError:
            pass
        try:
            os.remove(gecici)
        except OSError:
            pass
        raise


def _yardimci_komutu(pid, kurulum, gunluk):
    """Çalışan dağıtım türüne uygun, ebeveyn bekleyen yardımcı komutunu kurar."""
    if getattr(sys, "frozen", False):
        yardimci = os.path.join(
            tempfile.gettempdir(), f"basit-guncelleyici-{pid}-{uuid.uuid4().hex}.exe"
        )
        shutil.copy2(sys.executable, yardimci)
        komut = [yardimci, "--_kurulum_yardimcisi", str(pid), kurulum, gunluk]
        return yardimci, komut, yardimci

    betik = os.path.abspath(sys.argv[0])
    komut = [sys.executable, betik, "--_kurulum_yardimcisi", str(pid), kurulum, gunluk]
    return sys.executable, komut, None


def _kurulum_yardimcisi(pid, kurulum, gunluk, yardimci_dosyasi=None):
    """Önce güncelleyici sürecinin bitmesini bekler, sonra sessiz kurulumu çalıştırır."""
    import ctypes
    from ctypes import wintypes

    sonuc = 1
    try:
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
        kernel32.OpenProcess.restype = wintypes.HANDLE
        kernel32.WaitForSingleObject.argtypes = (wintypes.HANDLE, wintypes.DWORD)
        kernel32.WaitForSingleObject.restype = wintypes.DWORD
        kernel32.CloseHandle.argtypes = (wintypes.HANDLE,)
        kernel32.CloseHandle.restype = wintypes.BOOL

        esleme = kernel32.OpenProcess(0x00100000, False, int(pid))  # SYNCHRONIZE
        if esleme:
            try:
                bekleme = kernel32.WaitForSingleObject(esleme, 0xFFFFFFFF)  # INFINITE
                if bekleme != 0:  # WAIT_OBJECT_0
                    raise OSError(ctypes.get_last_error(), "Güncelleyici süreci beklenemedi")
            finally:
                kernel32.CloseHandle(esleme)
        elif ctypes.get_last_error() != 87:  # ERROR_INVALID_PARAMETER: süreç zaten kapanmış
            raise OSError(ctypes.get_last_error(), "Güncelleyici sürecine erişilemedi")

        os.makedirs(os.path.dirname(gunluk), exist_ok=True)
        komut = [
            kurulum,
            "/VERYSILENT",
            "/SUPPRESSMSGBOXES",
            "/NORESTART",
            "/SP-",
            "/CLOSEAPPLICATIONS",
            "/NORESTARTAPPLICATIONS",
            f"/LOG={gunluk}",
        ]
        kurucu = subprocess.Popen(
            komut,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=0x00000008 | 0x00000200,  # DETACHED_PROCESS | NEW_PROCESS_GROUP
        )
        sonuc = kurucu.wait()
        with open(gunluk, "a", encoding="utf-8") as f:
            f.write(f"Kurulum çıkış kodu: {sonuc}\n")
    except Exception as e:
        try:
            os.makedirs(os.path.dirname(gunluk), exist_ok=True)
            with open(gunluk, "a", encoding="utf-8") as f:
                f.write(f"Basit güncelleyici hatası: {e}\n")
        except OSError:
            pass
    finally:
        if yardimci_dosyasi:
            try:
                komut_son = (
                    f'timeout /t 2 /nobreak >nul & del /f /q "{yardimci_dosyasi}"'
                )
                subprocess.Popen(
                    [os.environ.get("COMSPEC", "cmd.exe"), "/d", "/c", komut_son],
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=0x00000008 | 0x00000200,
                )
            except OSError:
                pass
    return sonuc


def guncelleme_kontrol():
    """Yeni sürüm varsa kullanıcıya bilgi mesajı yazar. Hata veya çevrimdışında sessiz kalır."""
    if os.environ.get("BASIT_GUNCELLEME_KAPAT") == "1":
        return
    if not GITHUB_DEPO or GITHUB_DEPO == "XXXX/XXXXX":
        return

    yeni_surum = _onbellekten_oku()
    if yeni_surum is None:
        try:
            veri = _son_surumu_al(zaman_asimi=1.5)
            yeni_surum = (veri or {}).get("tag_name", "").lstrip("vV")
            if yeni_surum:
                _onbellege_yaz(yeni_surum)
        except Exception:
            return

    if yeni_surum and _surum_demeti(yeni_surum) > _surum_demeti(__version__):
        print(
            f"Basit'in yeni sürümü mevcut (v{yeni_surum})! "
            f"github.com/{GITHUB_DEPO} linkinden, etkileşimli modda 'guncelle' yazarak "
            f"veya terminalde 'basit --guncelle' ile güncelleyebilirsin!"
        )


def guncelle():
    """En son sürümü GitHub Releases'tan indirir ve mevcut kurulumun üzerine kurar."""
    if not GITHUB_DEPO or GITHUB_DEPO == "XXXX/XXXXX":
        print("Güncelleme için önce basit/guncelle.py içindeki GITHUB_DEPO adresini ayarlayın.")
        return 1

    print("Yeni sürüm denetleniyor...")
    try:
        veri = _son_surumu_al(zaman_asimi=8.0)
    except Exception as e:
        print(f"Güncelleme sunucusuna ulaşılamadı: {e}")
        return 1

    yeni_surum = (veri or {}).get("tag_name", "").lstrip("vV")
    if not yeni_surum:
        print("Yayınlanmış sürüm bilgisi bulunamadı.")
        return 1

    if _surum_demeti(yeni_surum) <= _surum_demeti(__version__):
        print(f"Basit zaten güncel (v{__version__}).")
        return 0

    print(f"Yeni sürüm bulundu: v{yeni_surum} (mevcut: v{__version__})")

    if sys.platform.startswith("win"):
        for varlik in veri.get("assets", []):
            ad = varlik.get("name", "")
            indirme_url = varlik.get("browser_download_url", "")
            if ad.lower() == "basit-kurulum.exe" and indirme_url:
                hedef = os.path.join(
                    tempfile.gettempdir(), f"basit-kurulum-{yeni_surum}-{os.getpid()}.exe"
                )
                print(f"İndiriliyor: {ad}...")
                try:
                    _kurulum_indir(
                        indirme_url, hedef, varlik.get("size"), varlik.get("digest")
                    )
                except Exception as e:
                    print(f"İndirme başarısız: {e}")
                    return 1
                gunluk = _kurulum_gunluk_yolu(yeni_surum)
                try:
                    _, komut, yardimci_dosyasi = _yardimci_komutu(
                        os.getpid(), hedef, gunluk
                    )
                    secenekler = {
                        "stdin": subprocess.DEVNULL,
                        "stdout": subprocess.DEVNULL,
                        "stderr": subprocess.DEVNULL,
                        "close_fds": True,
                    }
                    if sys.platform.startswith("win"):
                        secenekler["creationflags"] = 0x00000008 | 0x00000200
                    subprocess.Popen(komut, **secenekler)
                except Exception as e:
                    if "yardimci_dosyasi" in locals() and yardimci_dosyasi:
                        try:
                            os.remove(yardimci_dosyasi)
                        except OSError:
                            pass
                    print(f"Güncelleme başlatılamadı: {e}")
                    print(f"İndirdiğin kurulum dosyasını elle çalıştırabilirsin: {hedef}")
                    return 1
                print("Kurulum, Basit kapandıktan sonra sessizce başlayacak.")
                print(f"Kurulum günlüğü: {gunluk}")
                return GUNCELLEME_BASLADI

    print(f"Bu sistem için otomatik kurulum bulunamadı. İndirme sayfası: https://github.com/{GITHUB_DEPO}/releases/latest")
    return 1
