# Basit Dili - VS Code Uzantısı

`.basit` ve `.basit3d` dosyaları için:

- **Renklendirme**: anahtar kelimeler, metinler, `{değişken}` ara değerleri, sayılar, işlev adları, yerleşik işlevler ve eklentiler ayrı renklerde.
- **Hata işaretleme**: sözdizimi hataları kırmızı dalgalı çizgiyle gösterilir. Üzerine gelince hata kodu ve açıklama görünür (ör. `BAS101`).
- **Çalıştırma**: `F5`, `Ctrl+F5` ya da üstteki ▶ düğmesi, açık Basit dosyasını entegre terminalde çalıştırır. Dosya kaydedilmemişse VS Code önce kaydeder.
- **Kod parçacıkları**: `eger`, `iken`, `her`, `islev`, `dene` yazıp Tab'a basarak blok iskeleti eklenir.

`.basit3d` dosyalarını çalıştırmak için seçili Python ortamında Panda3D
kurulmuş olmalıdır. Resmi VSIX çalıştırıcısı motoru paketin içinde taşır.
Panda3D'nin BSD lisans metni VSIX paketine dahil edilir.

Hata ayıklayıcı (breakpoint, adım adım) yoktur. F5 yalnızca programı çalıştırır.

## Kurulum

### Hazır paket ile
1. `basit-dili-vscode-*.vsix` dosyasını indir.
2. VS Code'da `Ctrl+Shift+X`, sağ üstteki `...` menüsü, **Install from VSIX...**, dosyayı seç.
3. VS Code'u yeniden yükle (`Ctrl+Shift+P`, **Developer: Reload Window**).

### Depodan kendin derleyerek
Proje klasöründe `python build/derle.py --vsix` çalıştır. Sonunda `build/basit-dili.vsix` oluşur. Bu paket, derlediğin sistem için Python gerektirmeyen çalıştırılabilir dosyayı içerir.

### Geliştirme modunda
Bu klasörü VS Code'da aç ve `F5`'e bas. Yeni bir pencere açılır ve eklenti orada çalışır.

## Çalıştırılabilir dosyayı nasıl bulur?

Sırayla bakar:

1. `basit.calistiriciYolu` ayarında gösterilen dosya.
2. Eklentinin içindeki `bin/` klasörü (`basit-win.exe`, `basit-macos` ya da `basit-linux`). Python gerekmez.
3. `.basit` dosyasının yakınındaki (ya da üst klasörlerdeki) `basit.py`. Bu durumda Python gerekir ve `basit.python` ayarındaki komut kullanılır.

## Ayarlar

- `basit.calistiriciYolu`: Çalıştırılabilir dosyanın tam yolu. Boş bırakırsan yukarıdaki sıra kullanılır.
- `basit.python`: `basit.py` ile çalışırken kullanılacak Python komutu. Varsayılan `python`.

## Sınırlar

- Hata denetimi çalıştırmadan yapılır, yalnızca **sözdizimi** hatalarını yakalar: eksik `bitti`, kapanmayan tırnak, tanınmayan karakter, yanlış yerdeki ifade.
- `yaz(bilinmeyen)` gibi **tanımsız değişken** ya da `[1][5]` gibi **çalışma zamanı** hataları programı çalıştırana kadar görünmez.
- Denetim, parser ilk hatada durur; dosyada birden fazla sözdizimi hatası varsa her seferinde biri gösterilir.
