"""Basit için küçük, çevrimdışı çalışabilen masaüstü IDE'si."""

import codecs
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

from basit import __version__
from basit.eklentiler import YERLESIK
from basit.yardim import KONULAR, yardim_metni


RENK = {
    "zemin": "#0b1020",
    "panel": "#111a2e",
    "panel2": "#17233b",
    "kenar": "#24314b",
    "metin": "#e5edf8",
    "soluk": "#91a2bd",
    "vurgu": "#62d6c5",
    "mor": "#c4a7ff",
    "yesil": "#a6e3a1",
    "turuncu": "#ffbd7a",
    "mavi": "#82c8ff",
    "yorum": "#7888a4",
    "kirmizi": "#ff7b86",
}

_TOKEN = re.compile(
    r"(?P<yorum>\#.*$)"
    r"|(?P<metin>'''[\s\S]*?'''|\"\"\"[\s\S]*?\"\"\"|"
    r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\")"
    r"|(?P<sayi>\b\d+(?:[.,]\d+)?\b)"
    r"|(?P<islev>\bislev\s+[A-Za-z_ğüşöçıİĞÜŞÖÇ][\wğüşöçıİĞÜŞÖÇ]*)"
    r"|(?P<anahtar>\b(?:eger|eğer|degilse|değilse|iken|her|icinde|içinde|"
    r"tekrar|kez|islev|işlev|dondur|döndür|bitti|dene|yakala|firlat|"
    r"eklenti|ve|veya|degil|değil|dogru|doğru|yanlis|yanlış|bos|boş)\b)",
    re.MULTILINE,
)

_SABLONLAR = {
    "Selamlaşma": "# İlk Basit programın\nisim = sor('Adın ne? ')\nyaz('Merhaba {isim}!')\n",
    "Hesap makinesi": "# Sayıları değiştirip tekrar çalıştır\na = 12\nb = 4\nyaz('Toplam: {a + b}')\nyaz('Çarpım: {a * b}')\n",
    "Tekrar": "# 1'den 5'e kadar say\ntekrar 5 kez\n    yaz('Basit ile merhaba!')\nbitti\n",
    "İşlev": "islev kare(x)\n    dondur x * x\nbitti\n\nyaz('7 sayısının karesi: {kare(7)}')\n",
}

_PAKETLER = (
    ("Windows kurucusu", "basit-kurulum.exe", "Basit'i Windows'a kur"),
    ("Linux uygulaması", "basit-linux", "Python gerektirmeyen Linux dosyası"),
    ("macOS uygulaması", "basit-macos", "Python gerektirmeyen macOS dosyası"),
    ("VS Code uzantısı", "basit-dili.vsix", ".basit renklendirme ve çalıştırma desteği"),
)
_SON_SURUM = "https://github.com/zeromytheruster/basit-dili/releases/latest"


class IDE:
    """Hızlı başlangıç, kod editörü, konsol, yardım ve paketler penceresi."""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title(f"Basit IDE {__version__}")
        self.root.geometry("1180x780")
        self.root.minsize(900, 600)
        self.root.configure(bg=RENK["zemin"])
        self.dosya_yolu = None
        self.degisti = False
        self.islem = None
        self.vim_aktif = False
        self.vim_kip = "normal"
        self._renk_zamani = None
        self._stil_ayarla()
        self._arayuz_kur()

    def _stil_ayarla(self):
        stil = ttk.Style(self.root)
        try:
            stil.theme_use("clam")
        except tk.TclError:
            pass
        stil.configure(".", background=RENK["zemin"], foreground=RENK["metin"],
                       font=("Segoe UI", 10))
        stil.configure("TFrame", background=RENK["zemin"])
        stil.configure("Panel.TFrame", background=RENK["panel"])
        stil.configure("TLabel", background=RENK["zemin"], foreground=RENK["metin"])
        stil.configure("Muted.TLabel", background=RENK["zemin"], foreground=RENK["soluk"])
        stil.configure("Card.TLabel", background=RENK["panel"], foreground=RENK["metin"])
        stil.configure("Title.TLabel", font=("Segoe UI Semibold", 22), foreground=RENK["metin"])
        stil.configure("Subtitle.TLabel", font=("Segoe UI", 11), foreground=RENK["soluk"])
        stil.configure("TButton", background=RENK["panel2"], foreground=RENK["metin"],
                       borderwidth=0, padding=(12, 8))
        stil.map("TButton", background=[("active", "#243655"), ("pressed", "#1e3150")])
        stil.configure("Accent.TButton", background="#167d79", foreground="#ffffff",
                       font=("Segoe UI Semibold", 10))
        stil.map("Accent.TButton", background=[("active", "#20968f")])
        stil.configure("TNotebook", background=RENK["zemin"], borderwidth=0)
        stil.configure("TNotebook.Tab", background=RENK["panel"], foreground=RENK["soluk"],
                       padding=(14, 9))
        stil.map("TNotebook.Tab", background=[("selected", RENK["panel2"])],
                 foreground=[("selected", RENK["vurgu"])])
        stil.configure("TEntry", fieldbackground=RENK["panel2"], foreground=RENK["metin"],
                       insertcolor=RENK["metin"], borderwidth=0, padding=7)
        stil.configure("TCombobox", fieldbackground=RENK["panel2"], foreground=RENK["metin"])

    def _arayuz_kur(self):
        self.root.protocol("WM_DELETE_WINDOW", self.kapat)
        self.root.bind_all("<Control-n>", lambda _e: (self.yeni_dosya(), "break")[1])
        self.root.bind_all("<Control-o>", lambda _e: (self.dosya_ac(), "break")[1])
        self.root.bind_all("<Control-s>", lambda _e: (self.kaydet(), "break")[1])
        self.root.bind_all("<Control-f>", lambda _e: (self.bul(), "break")[1])
        self.root.bind_all("<Control-g>", lambda _e: (self.satira_git(), "break")[1])
        self.root.bind_all("<Control-h>", lambda _e: (self.degistir(), "break")[1])
        self.root.bind_all("<F5>", lambda _e: (self.calistir(), "break")[1])

        ust = ttk.Frame(self.root, style="Panel.TFrame", padding=(16, 10))
        ust.pack(fill="x")
        ttk.Label(ust, text="BASİT", font=("Segoe UI Semibold", 17),
                  foreground=RENK["vurgu"], background=RENK["panel"]).pack(side="left")
        ttk.Label(ust, text=f"  STUDIO  ·  {__version__}", background=RENK["panel"],
                  foreground=RENK["soluk"]).pack(side="left", padx=(5, 22))
        ttk.Button(ust, text="Yeni", command=self.yeni_dosya).pack(side="left", padx=3)
        ttk.Button(ust, text="Aç", command=self.dosya_ac).pack(side="left", padx=3)
        ttk.Button(ust, text="Kaydet", command=self.kaydet).pack(side="left", padx=3)
        ttk.Button(ust, text="▶  Çalıştır  F5", style="Accent.TButton",
                   command=self.calistir).pack(side="left", padx=(10, 3))
        self.vim_dugmesi = ttk.Button(ust, text="Vim kipi: kapalı", command=self.vim_degistir)
        self.vim_dugmesi.pack(side="right")

        govde = ttk.Frame(self.root, padding=(12, 10, 12, 5))
        govde.pack(fill="both", expand=True)
        self.sayfalar = ttk.Notebook(govde)
        self.sayfalar.pack(fill="both", expand=True)
        self.baslangic = ttk.Frame(self.sayfalar, padding=26)
        self.editor_sayfasi = ttk.Frame(self.sayfalar, padding=10)
        self.paket_sayfasi = ttk.Frame(self.sayfalar, padding=20)
        self.yardim_sayfasi = ttk.Frame(self.sayfalar, padding=14)
        self.sayfalar.add(self.baslangic, text="  Başlangıç  ")
        self.sayfalar.add(self.editor_sayfasi, text="  Kod Editörü  ")
        self.sayfalar.add(self.paket_sayfasi, text="  Paketler  ")
        self.sayfalar.add(self.yardim_sayfasi, text="  Yardım  ")
        self._baslangic_kur()
        self._editor_kur()
        self._paketler_kur()
        self._yardim_kur()

        self.durum = tk.StringVar(value="Hazır  ·  Ctrl+N yeni dosya  ·  F5 çalıştır")
        alt = ttk.Frame(self.root, style="Panel.TFrame", padding=(14, 7))
        alt.pack(fill="x", side="bottom")
        ttk.Label(alt, textvariable=self.durum, background=RENK["panel"],
                  foreground=RENK["soluk"]).pack(side="left")
        self.satir_durum = ttk.Label(alt, text="Satır 1, Sütun 1", background=RENK["panel"],
                                     foreground=RENK["soluk"])
        self.satir_durum.pack(side="right")

    def _baslangic_kur(self):
        ttk.Label(self.baslangic, text="Kod yazmaya hemen başla", style="Title.TLabel").pack(anchor="w")
        ttk.Label(self.baslangic,
                  text="Basit'in sade editörü, çalıştırıcısı ve öğrenme alanı tek pencerede.",
                  style="Subtitle.TLabel").pack(anchor="w", pady=(6, 22))
        kartlar = ttk.Frame(self.baslangic)
        kartlar.pack(fill="x", anchor="w")
        self._kart(kartlar, "Hızlı Başlangıç", "Hazır örneklerden birini aç, düzenle ve F5 ile çalıştır.",
                   "Yeni program oluştur", self.hizli_baslangic, vurgulu=True)
        self._kart(kartlar, "Dosya aç", "Bilgisayarındaki .basit dosyasını düzenlemeye devam et.",
                   "Dosya seç", self.dosya_ac)
        self._kart(kartlar, "Paketler ve eklentiler", "Resmi indirmeler, VS Code uzantısı ve eklenti rehberi.",
                   "Paketleri keşfet", lambda: self.sayfa_goster(2))
        ttk.Label(self.baslangic, text="Kısa yollar", font=("Segoe UI Semibold", 12)).pack(
            anchor="w", pady=(20, 7))
        ttk.Label(self.baslangic,
                  text="Ctrl+N  Yeni dosya     Ctrl+O  Dosya aç     Ctrl+S  Kaydet\n"
                       "Ctrl+F  Bul                 F5  Çalıştır          Vim kipi  Esc / i / :w / :q",
                  style="Subtitle.TLabel", justify="left").pack(anchor="w")
        ttk.Button(self.baslangic, text="Başka bir örnek seç…", command=self.ornek_sec).pack(
            anchor="w", pady=(12, 0))

    def _kart(self, parent, baslik, aciklama, dugme, komut, vurgulu=False):
        kart = ttk.Frame(parent, style="Panel.TFrame", padding=17)
        kart.pack(fill="x", pady=6)
        ttk.Label(kart, text=baslik, style="Card.TLabel",
                  font=("Segoe UI Semibold", 12)).pack(anchor="w")
        ttk.Label(kart, text=aciklama, style="Card.TLabel").pack(anchor="w", pady=(4, 10))
        ttk.Button(kart, text=dugme, command=komut,
                   style="Accent.TButton" if vurgulu else "TButton").pack(anchor="w")

    def _editor_kur(self):
        bar = ttk.Frame(self.editor_sayfasi)
        bar.pack(fill="x", pady=(0, 8))
        self.dosya_etiketi = ttk.Label(bar, text="adsız.basit", style="Muted.TLabel")
        self.dosya_etiketi.pack(side="left")
        ttk.Button(bar, text="Denetle", command=self.denetle).pack(side="right", padx=3)
        ttk.Button(bar, text="Satıra git", command=self.satira_git).pack(side="right", padx=3)
        ttk.Button(bar, text="Değiştir", command=self.degistir).pack(side="right", padx=3)
        ttk.Button(bar, text="Yeni", command=self.yeni_dosya).pack(side="right", padx=3)

        ana = ttk.Panedwindow(self.editor_sayfasi, orient="vertical")
        ana.pack(fill="both", expand=True)
        ust = ttk.Frame(ana)
        alt = ttk.Frame(ana)
        ana.add(ust, weight=4)
        ana.add(alt, weight=1)

        renkler = {"bg": "#0b1220", "fg": RENK["metin"], "insertbackground": "#ffffff",
                   "selectbackground": "#254d68", "selectforeground": "#ffffff"}
        self.satirlar = tk.Text(ust, width=5, padx=8, pady=9, state="disabled", wrap="none",
                                background="#111a2a", foreground="#657693", relief="flat",
                                font=("Cascadia Code", 11), takefocus=0)
        self.satirlar.pack(side="left", fill="y")
        dusey = ttk.Scrollbar(ust, orient="vertical")
        yatay = ttk.Scrollbar(ust, orient="horizontal")
        self.kod = tk.Text(ust, wrap="none", undo=True, padx=12, pady=9, relief="flat",
                           font=("Cascadia Code", 11), **renkler,
                           yscrollcommand=lambda a, b: self._kaydir(a, b, dusey))
        self.kod.pack(side="left", fill="both", expand=True)
        dusey.configure(command=self._ikili_kaydir)
        dusey.pack(side="right", fill="y")
        yatay.configure(command=self.kod.xview)
        self.kod.configure(xscrollcommand=yatay.set)
        yatay.pack(side="bottom", fill="x")
        self.kod.bind("<<Modified>>", self._degisti)
        self.kod.bind("<KeyRelease>", self._imlec_guncelle)
        self.kod.bind("<ButtonRelease-1>", self._imlec_guncelle)
        self.kod.bind("<KeyPress>", self._vim_tusu, add="+")
        self.kod.bind("<Escape>", self._vim_escape, add="+")
        self._renk_tagleri()
        self._satir_numaralari()

        cikti_baslik = ttk.Frame(alt)
        cikti_baslik.pack(fill="x")
        ttk.Label(cikti_baslik, text="ÇIKTI", foreground=RENK["vurgu"],
                  font=("Segoe UI Semibold", 9)).pack(side="left")
        ttk.Button(cikti_baslik, text="Temizle", command=self.cikti_temizle).pack(side="right")
        ttk.Button(cikti_baslik, text="Durdur", command=self.durdur).pack(side="right", padx=4)
        self.cikti = tk.Text(alt, height=7, state="disabled", wrap="word", relief="flat",
                             background="#080d18", foreground="#c6d5e8",
                             insertbackground="#ffffff", font=("Cascadia Code", 10), padx=10, pady=7)
        self.cikti.pack(fill="both", expand=True, pady=(5, 5))
        girdi = ttk.Frame(alt)
        girdi.pack(fill="x")
        ttk.Label(girdi, text="Girdi ›", foreground=RENK["vurgu"]).pack(side="left", padx=(0, 7))
        self.girdi = ttk.Entry(girdi)
        self.girdi.pack(side="left", fill="x", expand=True)
        self.girdi.bind("<Return>", self.girdi_gonder)
        ttk.Button(girdi, text="Gönder", command=self.girdi_gonder).pack(side="left", padx=(6, 0))
        self.vim_komut = ttk.Entry(alt)
        self.vim_komut.bind("<Return>", self.vim_komut_calistir)

    def _renk_tagleri(self):
        for tag, renk in (("anahtar", RENK["mor"]), ("islev", RENK["mavi"]),
                          ("metin", RENK["yesil"]), ("sayi", RENK["turuncu"]),
                          ("yorum", RENK["yorum"])):
            self.kod.tag_configure(tag, foreground=renk)
        self.kod.tag_configure("ara_deger", foreground=RENK["vurgu"],
                               font=("Cascadia Code", 11, "bold"))

    def _satir_numaralari(self):
        sayi = int(self.kod.index("end-1c").split(".")[0])
        self.satirlar.configure(state="normal")
        self.satirlar.delete("1.0", "end")
        self.satirlar.insert("1.0", "\n".join(str(i) for i in range(1, sayi + 1)))
        self.satirlar.configure(state="disabled")

    def _kaydir(self, ilk, son, kaydirma_cubugu):
        kaydirma_cubugu.set(ilk, son)
        self.satirlar.yview_moveto(ilk)

    def _ikili_kaydir(self, *args):
        self.kod.yview(*args)
        self.satirlar.yview(*args)

    def _degisti(self, _olay=None):
        if self.kod.edit_modified():
            self.kod.edit_modified(False)
            self.degisti = True
            self._baslik_guncelle()
            self._satir_numaralari()
            if self._renk_zamani:
                self.root.after_cancel(self._renk_zamani)
            self._renk_zamani = self.root.after(220, self._renklendir)

    def _renklendir(self):
        self._renk_zamani = None
        kaynak = self.kod.get("1.0", "end-1c")
        for tag in ("anahtar", "islev", "metin", "sayi", "yorum"):
            self.kod.tag_remove(tag, "1.0", "end")
        for eslesme in _TOKEN.finditer(kaynak):
            tag = eslesme.lastgroup
            bas = f"1.0+{eslesme.start()}c"
            son = f"1.0+{eslesme.end()}c"
            self.kod.tag_add(tag, bas, son)
            if tag == "metin":
                icerik = kaynak[eslesme.start():eslesme.end()]
                for ara in re.finditer(r"\{[^{}\n]+\}", icerik):
                    ara_bas = eslesme.start() + ara.start()
                    ara_son = eslesme.start() + ara.end()
                    self.kod.tag_add("ara_deger", f"1.0+{ara_bas}c", f"1.0+{ara_son}c")

    def _imlec_guncelle(self, _olay=None):
        satir, sutun = self.kod.index("insert").split(".")
        self.satir_durum.configure(text=f"Satır {satir}, Sütun {int(sutun) + 1}")

    def _baslik_guncelle(self):
        ad = os.path.basename(self.dosya_yolu) if self.dosya_yolu else "adsız.basit"
        yildiz = " *" if self.degisti else ""
        self.dosya_etiketi.configure(text=ad + yildiz)
        self.root.title(f"{ad}{yildiz} — Basit IDE {__version__}")

    def _metin_yukle(self, metin, yol=None, degisti=False):
        self.kod.delete("1.0", "end")
        self.kod.insert("1.0", metin)
        self.kod.edit_modified(False)
        self.dosya_yolu = str(yol) if yol else None
        self.degisti = degisti
        self._satir_numaralari()
        self._renklendir()
        self._baslik_guncelle()
        self.kod.focus_set()

    def degisiklik_sor(self):
        if not self.degisti:
            return True
        cevap = messagebox.askyesnocancel("Kaydedilmemiş değişiklik", "Dosyayı kaydetmek ister misin?",
                                         parent=self.root)
        if cevap is None:
            return False
        return self.kaydet() if cevap else True

    def yeni_dosya(self):
        if self.degisiklik_sor():
            self._metin_yukle("")
            self.sayfa_goster(1)

    def hizli_baslangic(self):
        if not self.degisiklik_sor():
            return
        secim = "Selamlaşma"
        if secim not in _SABLONLAR:
            messagebox.showinfo("Örnek seçimi", "Şablon adını listeden aynen yaz: " + ", ".join(_SABLONLAR),
                                parent=self.root)
            return
        self._metin_yukle(_SABLONLAR[secim], degisti=True)
        self.durum.set(f"{secim} şablonu açıldı  ·  Çalıştırmadan önce Ctrl+S ile kaydet")
        self.sayfa_goster(1)

    def ornek_sec(self):
        pencere = tk.Toplevel(self.root)
        pencere.title("Örnek program seç")
        pencere.transient(self.root)
        pencere.resizable(False, False)
        govde = ttk.Frame(pencere, padding=18)
        govde.pack(fill="both", expand=True)
        ttk.Label(govde, text="Açmak istediğin örneği seç:").pack(anchor="w", pady=(0, 8))
        secilen = tk.StringVar(value="Hesap makinesi")
        ttk.Combobox(govde, textvariable=secilen, values=list(_SABLONLAR),
                     state="readonly", width=32).pack(fill="x")
        sonuc = {"ad": None}

        def ac():
            sonuc["ad"] = secilen.get()
            pencere.destroy()

        dugmeler = ttk.Frame(govde)
        dugmeler.pack(fill="x", pady=(14, 0))
        ttk.Button(dugmeler, text="İptal", command=pencere.destroy).pack(side="right")
        ttk.Button(dugmeler, text="Örneği aç", style="Accent.TButton", command=ac).pack(
            side="right", padx=(0, 7))
        pencere.grab_set()
        pencere.wait_window()
        secim = sonuc["ad"]
        if secim not in _SABLONLAR or not self.degisiklik_sor():
            return
        self._metin_yukle(_SABLONLAR[secim], degisti=True)
        self.durum.set(f"{secim} örneği açıldı  ·  Çalıştırmadan önce Ctrl+S ile kaydet")
        self.sayfa_goster(1)

    def dosya_ac(self):
        if not self.degisiklik_sor():
            return
        yol = filedialog.askopenfilename(
            parent=self.root, title="Basit programı aç",
            filetypes=(("Basit programları", ("*.basit", "*.basit3d")), ("Metin dosyaları", "*.txt"),
                       ("Tüm dosyalar", "*.*")),
        )
        if yol:
            try:
                self._metin_yukle(Path(yol).read_text(encoding="utf-8"), yol)
                self.sayfa_goster(1)
            except (OSError, UnicodeError) as hata:
                messagebox.showerror("Dosya açılamadı", str(hata), parent=self.root)

    def kaydet(self):
        if not self.dosya_yolu:
            yol = filedialog.asksaveasfilename(
                parent=self.root, title="Basit programını kaydet", defaultextension=".basit",
                initialfile="programim.basit",
                filetypes=(("Basit programları", ("*.basit", "*.basit3d")), ("Tüm dosyalar", "*.*")),
            )
            if not yol:
                return False
            self.dosya_yolu = yol
        try:
            Path(self.dosya_yolu).write_text(self.kod.get("1.0", "end-1c"), encoding="utf-8")
            self.degisti = False
            self.kod.edit_modified(False)
            self._baslik_guncelle()
            self.durum.set(f"Kaydedildi  ·  {self.dosya_yolu}")
            return True
        except OSError as hata:
            messagebox.showerror("Kaydedilemedi", str(hata), parent=self.root)
            return False

    def _komut(self, *argumanlar):
        kok = Path(__file__).resolve().parents[1]
        if getattr(sys, "frozen", False):
            calistirici = sys.executable
            if os.path.basename(calistirici).lower() == "basit-ide.exe":
                calistirici = os.path.join(os.path.dirname(calistirici), "basit.exe")
            return [calistirici, *argumanlar]
        return [sys.executable, str(kok / "basit.py"), *argumanlar]

    def denetle(self):
        if not self.kaydet():
            return
        try:
            sonuc = subprocess.run(self._komut("--lint", self.dosya_yolu),
                                   cwd=os.path.dirname(self.dosya_yolu), capture_output=True,
                                   text=True, encoding="utf-8", errors="replace", timeout=15,
                                   creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
            metin = sonuc.stdout.strip() or ("Sözdizimi temiz. Program çalıştırılabilir." if sonuc.returncode == 0
                                             else sonuc.stderr.strip() or "Denetim tamamlanamadı.")
            self._cikti_yaz(metin + "\n")
            if sonuc.returncode:
                try:
                    satir = json.loads(sonuc.stdout).get("satir")
                    if isinstance(satir, int) and satir > 0:
                        self._satira_git(satir)
                except (ValueError, AttributeError):
                    pass
            self.sayfa_goster(1)
            self.durum.set("Denetim başarılı" if sonuc.returncode == 0 else "Sözdizimi hatası bulundu")
        except (OSError, subprocess.TimeoutExpired) as hata:
            messagebox.showerror("Denetim çalıştırılamadı", str(hata), parent=self.root)

    def calistir(self):
        if self.islem and self.islem.poll() is None:
            self.durum.set("Program zaten çalışıyor  ·  Önce Durdur'a bas")
            self.sayfa_goster(1)
            return
        if not self.kaydet():
            return
        try:
            denetim = subprocess.run(self._komut("--lint", self.dosya_yolu),
                                     cwd=os.path.dirname(self.dosya_yolu), capture_output=True,
                                     text=True, encoding="utf-8", errors="replace", timeout=15,
                                     creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
        except (OSError, subprocess.TimeoutExpired) as hata:
            messagebox.showerror("Program başlatılamadı", str(hata), parent=self.root)
            return
        if denetim.returncode != 0:
            self.cikti_temizle()
            self._cikti_yaz("Sözdizimi hatası:\n" + denetim.stdout + denetim.stderr)
            self.durum.set("Önce sözdizimi hatalarını düzelt")
            self.sayfa_goster(1)
            return
        env = os.environ.copy()
        env["PYTHONUNBUFFERED"] = "1"
        secenekler = {"cwd": os.path.dirname(self.dosya_yolu), "stdin": subprocess.PIPE,
                      "stdout": subprocess.PIPE, "stderr": subprocess.STDOUT,
                      "bufsize": 0, "env": env}
        if os.name == "nt":
            secenekler["creationflags"] = subprocess.CREATE_NO_WINDOW
        try:
            self.islem = subprocess.Popen(self._komut(self.dosya_yolu), **secenekler)
        except OSError as hata:
            messagebox.showerror("Program başlatılamadı", str(hata), parent=self.root)
            return
        self.cikti_temizle()
        self._cikti_yaz(f"Çalışıyor: {Path(self.dosya_yolu).name}\n")
        self.durum.set("Program çalışıyor  ·  sor() girdisini alttaki kutuya yaz")
        self.sayfa_goster(1)
        threading.Thread(target=self._cikti_oku, args=(self.islem,), daemon=True).start()

    def _cikti_oku(self, islem):
        cozumleyici = codecs.getincrementaldecoder("utf-8")("replace")
        try:
            while True:
                parca = islem.stdout.read(256)
                if not parca:
                    break
                metin = cozumleyici.decode(parca)
                if metin:
                    self.root.after(0, self._cikti_yaz, metin)
            son = cozumleyici.decode(b"", final=True)
            if son:
                self.root.after(0, self._cikti_yaz, son)
            kod = islem.wait()
            self.root.after(0, self._calisma_bitti, kod)
        except (OSError, tk.TclError):
            pass

    def _calisma_bitti(self, kod):
        self._cikti_yaz(f"\nProgram bitti  ·  çıkış kodu {kod}\n")
        self.durum.set("Program tamamlandı" if kod == 0 else f"Program hata koduyla bitti: {kod}")
        self.islem = None

    def _cikti_yaz(self, metin):
        self.cikti.configure(state="normal")
        self.cikti.insert("end", metin)
        self.cikti.see("end")
        self.cikti.configure(state="disabled")

    def cikti_temizle(self):
        self.cikti.configure(state="normal")
        self.cikti.delete("1.0", "end")
        self.cikti.configure(state="disabled")

    def girdi_gonder(self, _olay=None):
        if not self.islem or self.islem.poll() is not None:
            self.durum.set("Çalışan program girdi beklemiyor")
            return "break"
        metin = self.girdi.get()
        self.girdi.delete(0, "end")
        try:
            self.islem.stdin.write((metin + "\n").encode("utf-8"))
            self.islem.stdin.flush()
        except (BrokenPipeError, OSError):
            self.durum.set("Program artık girdi almıyor")
        self.girdi.focus_set()
        return "break"

    def durdur(self):
        if self.islem and self.islem.poll() is None:
            self.islem.terminate()
            self.durum.set("Program durduruluyor...")

    def bul(self):
        aranan = simpledialog.askstring("Kodda bul", "Aranacak metin:", parent=self.root)
        if not aranan:
            return
        bas = self.kod.index("insert")
        bulunan = self.kod.search(aranan, bas, stopindex="end", nocase=True)
        if not bulunan:
            bulunan = self.kod.search(aranan, "1.0", stopindex=bas, nocase=True)
        if bulunan:
            son = f"{bulunan}+{len(aranan)}c"
            self.kod.tag_remove("bulunan", "1.0", "end")
            self.kod.tag_configure("bulunan", background="#725d22", foreground="#ffffff")
            self.kod.tag_add("bulunan", bulunan, son)
            self.kod.mark_set("insert", son)
            self.kod.see(bulunan)
        else:
            messagebox.showinfo("Bul", "Metin bulunamadı.", parent=self.root)

    def _satira_git(self, satir):
        son_satir = int(self.kod.index("end-1c").split(".")[0])
        satir = max(1, min(satir, son_satir))
        self.kod.mark_set("insert", f"{satir}.0")
        self.kod.see("insert")
        self.kod.focus_set()

    def satira_git(self):
        satir = simpledialog.askinteger("Satıra git", "Satır numarası", minvalue=1, parent=self.root)
        if satir is not None:
            self.sayfa_goster(1)
            self._satira_git(satir)

    def degistir(self):
        aranan = simpledialog.askstring("Değiştir", "Aranacak metin", parent=self.root)
        if not aranan:
            return
        yeni = simpledialog.askstring("Değiştir", "Yeni metin", parent=self.root)
        if yeni is None:
            return
        kaynak = self.kod.get("1.0", "end-1c")
        adet = kaynak.count(aranan)
        if not adet:
            messagebox.showinfo("Değiştir", "Metin bulunamadı.", parent=self.root)
            return
        if messagebox.askyesno("Değiştir", f"{adet} eşleşmenin tamamı değiştirilsin mi?", parent=self.root):
            self.kod.edit_separator()
            self.kod.delete("1.0", "end")
            self.kod.insert("1.0", kaynak.replace(aranan, yeni))
            self.kod.edit_separator()
            self.durum.set(f"{adet} eşleşme değiştirildi")

    def vim_degistir(self):
        self.vim_aktif = not self.vim_aktif
        self.vim_kip = "normal" if self.vim_aktif else "insert"
        self.vim_dugmesi.configure(text=f"Vim kipi: {'açık · Esc / i' if self.vim_aktif else 'kapalı'}")
        self.durum.set("Vim normal kipi  ·  i yazma, h/j/k/l gezin, :w kaydet" if self.vim_aktif
                       else "Normal yazma kipi")
        self.kod.focus_set()

    def _vim_escape(self, _olay=None):
        if self.vim_aktif:
            self.vim_kip = "normal"
            self.durum.set("Vim normal kipi  ·  i yazma, :w kaydet, :q çık")
            self.kod.focus_set()
            return "break"
        return None

    def _vim_tusu(self, olay):
        if not self.vim_aktif or self.vim_kip == "insert":
            return None
        if olay.keysym == "Escape":
            self.vim_kip = "insert"
            self.durum.set("Vim yazma kipi  ·  Esc ile normal kipe dön")
            return "break"
        tusa = olay.char
        hareket = "hjkl0$"
        if tusa == "i":
            self.vim_kip = "insert"
            self.durum.set("Vim yazma kipi  ·  Esc ile normal kipe dön")
        elif tusa == "a":
            self.kod.mark_set("insert", "insert+1c")
            self.vim_kip = "insert"
            self.durum.set("Vim yazma kipi  ·  Esc ile normal kipe dön")
        elif tusa in hareket:
            konum = {"h": "insert-1c", "j": "insert+1line", "k": "insert-1line",
                     "l": "insert+1c", "0": "insert linestart", "$": "insert lineend"}[tusa]
            self.kod.mark_set("insert", konum)
            self.kod.see("insert")
        elif tusa == "x":
            self.kod.delete("insert", "insert+1c")
        elif tusa == ":":
            self.vim_komut.delete(0, "end")
            self.vim_komut.pack(fill="x", pady=(3, 0))
            self.vim_komut.insert(0, ":")
            self.vim_komut.focus_set()
        else:
            return "break"
        return "break"

    def vim_komut_calistir(self, _olay=None):
        komut = self.vim_komut.get().strip().lstrip(":")
        self.vim_komut.pack_forget()
        self.kod.focus_set()
        if komut == "w":
            self.kaydet()
        elif komut == "q":
            self.kapat()
        elif komut == "wq":
            if self.kaydet():
                self.kapat()
        else:
            self.durum.set("Vim komutları: :w kaydet  ·  :q çık  ·  :wq kaydet ve çık")
        return "break"

    def _paketler_kur(self):
        ttk.Label(self.paket_sayfasi, text="Paketler ve eklentiler", style="Title.TLabel").pack(anchor="w")
        ttk.Label(self.paket_sayfasi,
                  text="Yerleşik eklentiler hazır gelir. Resmi uygulama paketlerini GitHub Releases'tan indirebilirsin.",
                  style="Subtitle.TLabel", wraplength=850).pack(anchor="w", pady=(5, 14))
        resmi = ttk.Frame(self.paket_sayfasi, style="Panel.TFrame", padding=14)
        resmi.pack(fill="x", pady=(0, 12))
        ttk.Label(resmi, text="RESMİ İNDİRMELER", style="Card.TLabel",
                  font=("Segoe UI Semibold", 10)).pack(anchor="w", pady=(0, 8))
        for baslik, dosya, aciklama in _PAKETLER:
            satir = ttk.Frame(resmi, style="Panel.TFrame")
            satir.pack(fill="x", pady=3)
            ttk.Label(satir, text=baslik, width=22, style="Card.TLabel").pack(side="left")
            ttk.Label(satir, text=aciklama, style="Card.TLabel").pack(side="left", fill="x", expand=True)
            ttk.Button(satir, text="İndir", command=lambda d=dosya: self.paket_indir(d)).pack(side="right")
        ttk.Button(resmi, text="Tüm sürümleri gör", command=lambda: webbrowser.open(_SON_SURUM)).pack(
            anchor="e", pady=(8, 0))

        ttk.Label(self.paket_sayfasi, text="Yerleşik eklentiler", font=("Segoe UI Semibold", 13)).pack(
            anchor="w", pady=(4, 6))
        ttk.Label(self.paket_sayfasi,
                  text="Aşağıdaki eklentiler kurulu. Programında kullanmak için önce `eklenti ad` yaz.",
                  style="Subtitle.TLabel").pack(anchor="w", pady=(0, 7))
        liste_kapsayici = ttk.Frame(self.paket_sayfasi)
        liste_kapsayici.pack(fill="both", expand=True)
        liste = tk.Text(liste_kapsayici, height=8, wrap="word", state="normal", relief="flat",
                        background=RENK["panel"], foreground=RENK["metin"], padx=12, pady=9,
                        font=("Segoe UI", 10))
        for ad, kayit in sorted(YERLESIK.items()):
            islemler = ", ".join(sorted(kayit.belgeler))
            liste.insert("end", f"{ad:<12} {kayit.aciklama}\n    {islemler}\n\n")
        liste.configure(state="disabled")
        liste.pack(side="left", fill="both", expand=True)
        eklenti_cubugu = ttk.Scrollbar(liste_kapsayici, orient="vertical", command=liste.yview)
        liste.configure(yscrollcommand=eklenti_cubugu.set)
        eklenti_cubugu.pack(side="right", fill="y")
        ttk.Label(self.paket_sayfasi,
                  text="Proje eklentisi ekle: güvendiğin bir .py dosyasını proje/eklentiler/ klasörüne kopyalar. "
                       "Python eklentileri çalıştırılabilir kod içerir.",
                  style="Muted.TLabel", wraplength=850).pack(anchor="w", pady=(10, 6))
        ttk.Button(self.paket_sayfasi, text="Projeme yerel eklenti ekle…",
                   command=self.eklenti_ekle).pack(anchor="w")

    def paket_indir(self, dosya):
        adres = f"{_SON_SURUM}/download/{dosya}"
        webbrowser.open(adres)
        self.durum.set(f"Resmi indirme sayfası açıldı: {dosya}")

    def eklenti_ekle(self):
        kaynak = filedialog.askopenfilename(parent=self.root, title="Güvendiğin Python eklentisini seç",
                                            filetypes=(("Python eklentisi", "*.py"),))
        if not kaynak:
            return
        if not messagebox.askyesno(
                "Eklenti güvenliği",
                "Python eklentisi kod çalıştırabilir ve bilgisayarındaki dosyalara erişebilir. "
                "Bu dosyanın kaynağına güveniyor musun?",
                parent=self.root):
            return
        kok = os.path.dirname(self.dosya_yolu) if self.dosya_yolu else filedialog.askdirectory(
            parent=self.root, title="Eklentinin ekleneceği proje klasörünü seç")
        if not kok:
            return
        hedef_klasor = os.path.join(kok, "eklentiler")
        hedef = os.path.join(hedef_klasor, os.path.basename(kaynak))
        try:
            os.makedirs(hedef_klasor, exist_ok=True)
            if os.path.exists(hedef) and not messagebox.askyesno(
                    "Üzerine yazılsın mı?", f"{hedef} zaten var. Değiştirilsin mi?", parent=self.root):
                return
            shutil.copy2(kaynak, hedef)
            messagebox.showinfo("Eklenti eklendi", f"{hedef}\n\nProgramında: eklenti {Path(kaynak).stem}",
                                parent=self.root)
        except OSError as hata:
            messagebox.showerror("Eklenti eklenemedi", str(hata), parent=self.root)

    def _yardim_kur(self):
        sol = ttk.Frame(self.yardim_sayfasi, width=180)
        sol.pack(side="left", fill="y", padx=(0, 12))
        ttk.Label(sol, text="KONULAR", foreground=RENK["vurgu"],
                  font=("Segoe UI Semibold", 9)).pack(anchor="w", pady=(3, 7))
        self.konu_listesi = tk.Listbox(sol, width=21, height=20, relief="flat", activestyle="none",
                                       background=RENK["panel"], foreground=RENK["metin"],
                                       selectbackground="#167d79", selectforeground="#ffffff",
                                       font=("Segoe UI", 10))
        adlar = [("Genel rehber", None)] + [(ad.title(), ad) for ad in KONULAR]
        self._yardim_adlari = adlar
        for ad, _anahtar in adlar:
            self.konu_listesi.insert("end", ad)
        self.konu_listesi.pack(fill="y", expand=True)
        self.konu_listesi.bind("<<ListboxSelect>>", self._yardim_secildi)
        sag = ttk.Frame(self.yardim_sayfasi)
        sag.pack(side="left", fill="both", expand=True)
        arama = ttk.Frame(sag)
        arama.pack(fill="x", pady=(0, 7))
        self.yardim_ara = ttk.Entry(arama)
        self.yardim_ara.pack(side="left", fill="x", expand=True)
        self.yardim_ara.insert(0, "Yardımda ara…")
        self.yardim_ara.bind("<FocusIn>", self._yardim_arama_odak)
        self.yardim_ara.bind("<Return>", lambda _e: self.yardim_bul())
        ttk.Button(arama, text="Bul", command=self.yardim_bul).pack(side="left", padx=(5, 0))
        self.yardim_metni = tk.Text(sag, wrap="word", relief="flat", background=RENK["panel"],
                                    foreground=RENK["metin"], padx=17, pady=14,
                                    font=("Segoe UI", 10), spacing1=2, spacing3=3)
        cubuk = ttk.Scrollbar(sag, command=self.yardim_metni.yview)
        self.yardim_metni.configure(yscrollcommand=cubuk.set)
        self.yardim_metni.pack(side="left", fill="both", expand=True)
        cubuk.pack(side="right", fill="y")
        self.konu_listesi.selection_set(0)
        self._yardim_goster(None)

    def _yardim_arama_odak(self, _olay=None):
        if self.yardim_ara.get() == "Yardımda ara…":
            self.yardim_ara.delete(0, "end")

    def _yardim_secildi(self, _olay=None):
        secim = self.konu_listesi.curselection()
        if secim:
            self._yardim_goster(self._yardim_adlari[secim[0]][1])

    def _yardim_goster(self, konu):
        metin = yardim_metni(konu) if konu else yardim_metni()
        self.yardim_metni.configure(state="normal")
        self.yardim_metni.delete("1.0", "end")
        self.yardim_metni.insert("1.0", metin or "Yardım konusu bulunamadı.")
        self.yardim_metni.configure(state="disabled")

    def yardim_bul(self):
        aranan = self.yardim_ara.get().strip()
        if not aranan or aranan == "Yardımda ara…":
            return
        self.yardim_metni.configure(state="normal")
        bas = self.yardim_metni.index("insert")
        bulunan = self.yardim_metni.search(aranan, bas, stopindex="end", nocase=True)
        if not bulunan:
            bulunan = self.yardim_metni.search(aranan, "1.0", stopindex=bas, nocase=True)
        self.yardim_metni.tag_remove("aranan", "1.0", "end")
        if bulunan:
            son = f"{bulunan}+{len(aranan)}c"
            self.yardim_metni.tag_configure("aranan", background="#725d22", foreground="#ffffff")
            self.yardim_metni.tag_add("aranan", bulunan, son)
            self.yardim_metni.mark_set("insert", son)
            self.yardim_metni.see(bulunan)
        else:
            messagebox.showinfo("Yardımda ara", "Bu sayfada eşleşme bulunamadı.", parent=self.root)
        self.yardim_metni.configure(state="disabled")

    def sayfa_goster(self, indis):
        self.sayfalar.select(indis)
        if indis == 1:
            self.kod.focus_set()

    def kapat(self):
        if not self.degisiklik_sor():
            return
        if self.islem and self.islem.poll() is None:
            if messagebox.askyesno("Program çalışıyor", "Çalışan programı durdurup IDE'den çıkayım mı?",
                                   parent=self.root):
                self.islem.terminate()
            else:
                return
        self.root.destroy()

    def baslat(self):
        self.root.mainloop()
        return 0
