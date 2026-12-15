# Basit3D (1.2.2)

Basit3D, Basit programlarında temel şekiller, 3B konum ve dönüş, ölçek,
animasyon ve vektör hesabı tanımlar. Sahne tanımlama ve matematik işlevleri
Basit'in içindedir. Kaynak koddan çalıştırırken görüntüleme motoru isteğe
bağlıdır; resmi tek dosya çalıştırıcıları Panda3D'yi içine alır.

## Kurulum ve çalıştırma

Python 3.12, 3.13 veya 3.14 ortamında:

```text
python -m pip install -r basit3d-gereksinimler.txt
python basit3d.py ornekler/basit3d_ilk_sahne.basit3d
```

Resmi çalıştırıcıyı derlerken `build/derle.py` Panda3D motorunu da pakete alır.
Bu nedenle Windows kurulum dosyası ve VS Code paketindeki çalıştırıcı da 3B
sahneleri destekler. Windows test derlemesi yaklaşık 78 MB çıktı; diğer
platformların kesin boyutu kendi GitHub Actions derlemelerinde görülecek.

Basit3D başlatıcısı pencere motorunu ana iş parçacığında çalıştırır. Panda3D
penceresi açılmıyorsa önce sürücünün 3B hızlandırmayı desteklediğini
ve paketin aynı Python ortamına kurulduğunu kontrol et. Projeyi şu komutla
sözdizimi açısından denetleyebilirsin; lint görüntüleme penceresi açmaz:

```text
python basit3d.py --lint dosya.basit3d
```

## Temel API

```basit
eklenti basit3d
sahne('Benim oyunum', 960, 640, '#182235')
zemin('zemin', 0, 12, 'gri')
kutu('oyuncu', 0, 0, 1, 'mavi', 1, 2, 1)
kure('top', 2, 0, 1, 'turuncu', 0.5)
konum('top', 3, 0, 1)
donus('oyuncu', 0, 0, 45)
olcek('top', 0.75)
animasyon('top', 'konum', 3, 0, 3, 2)
yaz(mesafe3(0, 0, 0, 3, 4, 0))
basit3d_oynat()
```

Şekil adları sahne içinde benzersiz olmalı. Koordinatlar `(x, y, z)` olarak
verilir; `donus` derece kullanır. Renkler Türkçe temel adlar (`mavi`, `mor`,
`turuncu` vb.) veya `#RRGGBB` biçiminde yazılır. `animasyon` hedefe bir kez
ilerler; animasyon döngüsü, tuş girdisi, çarpışma ve oyun derleyicisi henüz
bu ilk dilim kapsamında değildir.

## Derleyici yönü

Bu sürümde `.basit3d` dosyası mevcut Basit yorumlayıcısıyla çalışır; özel bir
yerel kod derleyicisi değildir. Bu tercih aynı dil sözdizimini korur ve önce
şekiller ile sahne API'sini sınamayı sağlar. Sonraki geliştirmede Basit3D
proje doğrulama/derleme aracı, tuş girdisi, çarpışma ve oyun döngüsü ele
alınabilir. Python'dan bağımsız çalışma Basit 2.0 hedefinde kalır.
