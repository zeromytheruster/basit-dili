# Basit ile Programlamaya Giriş (Kısa Kitap)

Bu kitap Basit'in ana taşlarını öğretir: yazdırma, değişkenler, karar verme, tekrar, listeler, işlevler ve hatalar. Her örnek gerçekten çalıştırılıp doğrulanmıştır.

Kitabı okurken yanında bir terminal aç. Örnekleri yaz, çalıştır, sonra değiştirerek dene.

Çalıştırmak için, Basit'in bulunduğu klasörde:

```
python basit.py dosya.basit
```

---

## 1. İlk program

Program satır satır çalışır. `yaz` ekrana yazar.

```basit
yaz('Merhaba, dünya!')
yaz(2 + 3)
# Bu bir yorumdur, Basit onu okumaz.
yaz('Yorum satırı çıktıya girmez')
```

```cikti
Merhaba, dünya!
5
Yorum satırı çıktıya girmez
```

`#` işaretinden sonrası yorumdur. Yorumları kendine not bırakmak için kullan.

---

## 2. Değişkenler ve türler

Değişken, bir değere verdiğin addır. `=` ile tanımlanır.

```basit
ad = 'Zeynep'
yas = 12
boy = 1.55
ogrenci = dogru
yaz(ad, yas, boy, ogrenci)
yas += 1
yaz('{ad} artık {yas} yaşında')
```

```cikti
Zeynep 12 1.55 dogru
Zeynep artık 13 yaşında
```

Metnin içine değişken koymak için `{}` kullanılır. Süslü parantezin içine ifade de yazabilirsin: `'{yas * 2}'` gibi.

Her değerin bir türü vardır. `tur` onu söyler:

```basit
yaz(tur(5), tur(1.5), tur('a'), tur(dogru))
```

```cikti
sayi sayi metin mantik
```

Kullanıcıdan veri almak için `sor` kullanılır. Gelen değer metindir; sayı gerekiyorsa `sayi` ile çevir.

```basit
isim = sor('Adın ne? ')
yas = sayi(sor('Kaç yaşındasın? '))
yaz('Merhaba {isim}, {yas + 1} yaşına birazdan gireceksin')
```

---

## 3. Karar verme

`eger` bir koşula bakar. Koşul doğruysa bloğun içini çalıştırır.

```basit
sicaklik = 28
eger sicaklik > 30
    yaz('Çok sıcak')
degilse eger sicaklik > 20
    yaz('Hava güzel')
degilse
    yaz('Serin')
bitti
```

```cikti
Hava güzel
```

Her blok `bitti` ile kapanır. Girintiyi okunabilirlik için koy; Basit onu zorunlu tutmaz.

Koşulları birleştirmek için üç işleç vardır:

- `ve`: ikisi de doğruysa doğru
- `veya`: en az biri doğruysa doğru
- `degil`: doğruyu yanlış, yanlışı doğru yapar

```basit
yas = 17
ehliyet = yanlis
eger yas >= 18 ve ehliyet
    yaz('Araba kullanabilir')
degilse
    yaz('Kullanamaz')
bitti
```

```cikti
Kullanamaz
```

---

## 4. Tekrar

Aynı işi birkaç kez yapmak için `tekrar` kullanılır.

```basit
tekrar 3 kez
    yaz('Basit!')
bitti
```

```cikti
Basit!
Basit!
Basit!
```

Koşul doğru olduğu sürece tekrar etmek için `iken`:

```basit
sayac = 1
iken sayac <= 3
    yaz('sayaç:', sayac)
    sayac += 1
bitti
```

```cikti
sayaç: 1
sayaç: 2
sayaç: 3
```

Bir listenin her elemanı için `her` kullanılır. `aralik(1, 11)` 1'den 10'a kadar sayıları verir (11 dahil değil).

`dur` döngüyü tamamen bitirir. `devam` o turu atlayıp sonrakine geçer.

```basit
her i icinde aralik(1, 11)
    eger i % 2 == 0
        devam
    bitti
    eger i > 7
        dur
    bitti
    yaz(i)
bitti
```

```cikti
1
3
5
7
```

`%` kalan işlemidir. `i % 2 == 0` ifadesi sayının çift olduğunu söyler.

---

## 5. Listeler ve sözlükler

**Liste**, sıralı değerlerin kutusudur. Elemanlara sıra numarasıyla (indeks) erişilir. Sayım 0'dan başlar, `-1` sondaki elemandır.

```basit
meyveler = ['elma', 'armut', 'kiraz']
yaz(meyveler[0], meyveler[-1], uzunluk(meyveler))
ekle(meyveler, 'muz')
yaz(meyveler)
her m icinde meyveler
    yaz('- {m}')
bitti
```

```cikti
elma kiraz 3
['elma', 'armut', 'kiraz', 'muz']
- elma
- armut
- kiraz
- muz
```

**Sözlük**, anahtar ile değer eşleştirir. Bir kişinin adını, yaşını gibi bilgilerini tutmak için idealdir.

```basit
kisi = {'ad': 'Deniz', 'sinif': 7}
kisi['okul'] = 'Atatürk'
yaz(kisi['ad'], al(kisi, 'boy', 'bilinmiyor'))
her anahtar icinde kisi
    yaz(anahtar, ':', kisi[anahtar])
bitti
```

```cikti
Deniz bilinmiyor
ad : Deniz
sinif : 7
okul : Atatürk
```

`al(kisi, 'boy', 'bilinmiyor')` anahtar yoksa verdiğin varsayılan değeri döndürür. Doğrudan `kisi['boy']` yazarsan ve anahtar yoksa hata alırsın.

---

## 6. İşlevler

İşlev, bir işe isim verip istediğin zaman çağırmanı sağlar. `islev` ile tanımlanır, `dondur` sonucu geri verir.

```basit
islev selamla(isim)
    yaz('Merhaba {isim}!')
bitti

islev alan(en, boy)
    dondur en * boy
bitti

selamla('Ece')
yaz(alan(3, 4))
```

```cikti
Merhaba Ece!
12
```

İşlevler kendini de çağırabilir. Buna özyineleme denir. Her özyinelemenin bir durma koşulu olmalıdır.

```basit
islev fakt(n)
    eger n <= 1
        dondur 1
    bitti
    dondur n * fakt(n - 1)
bitti
yaz(fakt(5))
```

```cikti
120
```

İşlevin içinde tanımladığın değişkenler dışarıda görünmez. Bir işlevin dış değişkeni değiştirebilmesi için ona parametre olarak vermek daha temiz bir yoldur.

---

## 7. Hatalar

Program hata verdiğinde Basit hangi satırda ve hangi kodla hata olduğunu söyler:

```basit
sayilar = [1, 2, 3]
yaz(sayilar[5])
```

```cikti
Hata (satır 2, BAS301): İndeks sınır dışında (uzunluk 3, istenen 5)
  2 | yaz(sayilar[5])
```

Hata kodunun ilk rakamı hatanın türünü söyler: `1` yazım, `2` tanımsız isim, `3` sınır ve bölme, `4` tür hataları. Tam liste README'de.

Bazı hataları programın çökmeden yönetmesini istiyorsan `dene` ve `yakala` kullan:

```basit
dene
    yaz(10 / 0)
yakala hata
    yaz('Hata oldu:', hata)
bitti
yaz('Program devam ediyor')
```

```cikti
Hata oldu: Sıfıra bölme hatası
Program devam ediyor
```

Kendi hatanı üretmek için `firlat` kullanılır:

```basit
islev yas_kontrol(yas)
    eger yas < 0
        firlat('Yaş negatif olamaz')
    bitti
    dondur yas
bitti
dene
    yas_kontrol(-5)
yakala h
    yaz(h)
bitti
```

```cikti
Yaş negatif olamaz
```

---

## 8. Eklentiler

Basit'in bazı işlevleri eklentilerdedir. Eklentiyi `eklenti` ile yüklersin:

```basit
eklenti matematik
yaz(karekok(144), yuvarla(pi, 2))
```

```cikti
12 3.14
```

Yerleşik eklentiler: `matematik`, `rastgele`, `dosya`, `zaman`. Bir işlevin ne yaptığını `yardim('karekok')` ile öğrenebilirsin.

Kendi eklentini de yazabilirsin. Programın yanına `eklentiler/ad.py` koyup `eklenti ad` ile yüklersin. Örnek için `ornekler/eklenti_ornegi/` klasörüne bak.

---

## 9. Alıştırmalar

Cevaplara bakmadan önce kendin dene.

1. Kullanıcıdan iki sayı al, toplamını ve çarpımını yaz.
2. 1'den 100'e kadar olan sayılardan 3'e ya da 5'e bölünenlerin toplamını bul.
3. Bir sözlükte bir öğrencinin notlarını tut, ortalamasını yazdır.
4. Bir metnin palindrom olup olmadığını söyleyen bir işlev yaz (`ters` işlevi işine yarar).

## Sonraki adımlar

- Tüm işlevlerin listesi: `yardim()` yaz, ya da README'ye bak.
- Daha fazla örnek: `ornekler/` klasörü.
- Kendi eklentini yazmak ve katkıda bulunmak: `CONTRIBUTING.md`.
