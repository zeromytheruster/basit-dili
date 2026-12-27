# Basit 1.2.4

HER DAKIKA YENI KRITIK ÖZELLIKLER EKLENDI VE HATALAR DÜZELTILDI

## Koleksiyonlar

Yeni çekirdek işlevleri `liste_duz`, `liste_parcala`, `liste_say`,
`liste_bul`, `liste_esle`, `liste_sirala_ile`, `sozluk_birlestir`,
`sozluk_kopya`, `sozluk_filtrele` ve `sozluk_oge`.

```basit
yaz(liste_parcala([1, 2, 3, 4, 5], 2))
yaz(liste_sirala_ile([3, 1, 2], islev(x) -> -x))
yaz(sozluk_filtrele({'a': 1, 'b': 3}, islev(k, v) -> v > 2))
```

`liste_duz` bir düzey açar. `liste_esle` eşit uzunluk ister.
`sozluk_birlestir` çakışan anahtarda ikinci değeri kullanır.
`liste_bul` sonuç bulunamazsa `bos` verir.

## Metin ve tarih

`metin_tekrarla`, `metin_normalize`, `metin_sol_doldur`,
`metin_sag_doldur` ve `metin_satirlar` eklendi.
Unicode normalizasyonu NFC kullanır.

```basit
eklenti zaman
yaz(tarih_ekle('28.02.2024', 1))
yaz(tarih_farki('28.02.2024', '01.03.2024'))
yaz(artik_yil_mi(2024))
```

## Düzeltmeler ve araçlar

- Liste dilimleme ve uzatma için tam sayı denetimi.
- Başarısız içe aktarmanın yeniden denenebilmesi.
- \r kaçışının lexer tarafından tanınması.
- Türkçe başlık dönüşümleri.
- VS Code içinde eski lint sonuçlarının güncel tanıları ezmesinin önlenmesi.
- Yeni işlevlerin VS Code açıklamaları.
- Sürüm etiketinin paket sürümüyle eşleşmesinin denetlenmesi.
- Sürüm derlemesinin yalnızca etiket veya elle başlatma ile çalışması.
