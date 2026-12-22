# Basit 1.2.3

## Liste işlevleri

`liste_map`, `liste_filtrele` ve diğer `liste_*` işlevleri çekirdekte kullanılabilir.

```basit
yaz(liste_map([1, 2, 3], islev(x) -> x * 2))
yaz(liste_ortalama([2, 4, 6]))
```

## Grafik eklentisi

`eklenti grafik` ile mesafe, doğru denklemi, üçgen alanı ve çokgen alanı gibi geometri hesapları kullanılabilir. Eklenti metin ve sayısal sonuç üretir.

```basit
eklenti grafik
yaz(mesafe(0, 0, 3, 4))
yaz(pik([[0, 0], [4, 0], [0, 3]]))
```

## Metin ve zaman

Türkçe başlık dönüşümleri, metin dilimleme ve sıfır uzunluk davranışı iyileştirildi. ISO hafta numarası platformdan bağımsız tarih hesabıyla alınır.

## Araçlar

Çevrimdışı yardım ve VS Code işlev açıklamaları güncellendi. Web editöründeki çalıştırma düğmesi simülasyon davranışını açıkça belirtir.
