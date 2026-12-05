"""Konsol penceresi açmadan Basit IDE'yi başlatır (Windows kısayolu)."""

import tkinter as tk
from tkinter import messagebox

try:
    from basit.ide import IDE
    IDE().baslat()
except Exception as hata:
    pencere = tk.Tk()
    pencere.withdraw()
    messagebox.showerror("Basit IDE açılamadı", str(hata), parent=pencere)
    pencere.destroy()
