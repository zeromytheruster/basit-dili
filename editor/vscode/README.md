# Basit Dili - VS Code Uzantısı

`.basit` dosyaları için:

- **Renklendirme**: anahtar kelimeler, metinler, `{değişken}` ara değerleri, sayılar, işlev adları, yerleşik işlevler ve eklentiler ayrı renklerle gösterilir.
- **Hata işaretleme**: sözdizimi hataları kırmızı dalgalı çizgiyle gösterilir. Üzerine gelince hata kodu ve açıklama görünür (ör. `BAS101`).
- **Kod parçacıkları**: `eger`, `iken`, `her`, `islev`, `dene` yazıp Tab'a basarak blok iskeleti eklenir.

## Kurulum (Windows)

1. Bu klasörü VS Code eklentileri klasörüne kopyala:
   `%USERPROFILE%\.vscode\extensions\basit-dili-0.1.0`
2. VS Code'u tamamen kapatıp yeniden aç.
3. Bir `.basit` dosyası aç. Renkler görünmeli.

Alternatif: VS Code'da `editor/vscode` klasörünü aç ve `F5`'e bas. Yeni bir pencere açılır ve uzantı orada çalışır.

## Ayarlar

- `basit.python`: Python komutu. Varsayılan `python`. Çalışmazsa `py` ya da `python3` dene.
- `basit.basitPy`: `basit.py` dosyasının tam yolu. Boş bırakırsan uzantı `.basit` dosyasının yakınında ve üst klasörlerde arar. Depo içinde kullanıyorsan ayara gerek yok.

## Sınırlar

- Hata denetimi çalıştırmadan yapılır, yani yalnızca **sözdizimi** hatalarını yakalar: eksik `bitti`, kapanmayan tırnak, tanınmayan karakter, yanlış yerdeki ifade.
- `yaz(bilinmeyen)` gibi **tanımsız değişken** ya da `[1][5]` gibi **çalışma zamanı** hataları programı çalıştırana kadar görünmez.
- Denetim, parser ilk hatada durur; dosyada birden fazla sözdizimi hatası varsa her seferinde biri gösterilir.
