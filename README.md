<img width="1672" height="941" alt="Basit Programlama Dili Logosu" src="https://github.com/user-attachments/assets/1eef4ca9-9343-4245-b81f-6848ed442a88" />


# Basit

**Basit**, Türkçe yazılan ve Türkçe hata mesajları veren bir programlama dilidir. Anahtar kelimeleri Türkçedir, değişkenler, işlevler, listeler, sözlükler, hata yakalama ve dosya işlemlerini destekler. Tek bir Python dosyasıyla çalışır.

```
isim = sor('Adın ne? ')
yaz('Merhaba {isim}! Basit\'e hoş geldin.')

islev kare(x)
    dondur x * x
bitti

her i icinde aralik(1, 6)
    yaz('{i} sayısının karesi: {kare(i)}')
bitti
```

## Öğrenmek için

Kısa bir başlangıç kitabı: [docs/temel-kitap.md](docs/temel-kitap.md). Yazdırmadan işlevlere kadar ana konuları anlatır. Kitaptaki her örnek testlerle doğrulanır.

## Hızlı başlangıç

Python 3 gerekir (python.org). Proje Python 3.12 ile test edildi.

```
python basit.py ornekler/01_merhaba.basit    # bir program çalıştır
python basit.py                              # etkileşimli mod (cik yazarak çık)
python basit.py --surum                      # sürüm
python basit.py --ide                        # Basit masaüstü IDE'si
```

Etkileşimli konsolda `ide` yazınca IDE açılır; kapatınca konsol çalışmaya devam eder.

Kendi programını yazmak için `taslak/benim_programim.basit` dosyasını düzenle ve çalıştır:

```
python basit.py taslak/benim_programim.basit
```

## Dil özeti

1.2.4 yenilikleri için [sürüm notlarına](docs/surum-1.2.4.md) bak.
Liste parçalama, sıralama ve sözlük filtreleme çekirdekte hazırdır.
Metin doldurma ve Unicode normalizasyonu da doğrudan kullanılabilir.

```basit
yaz(liste_parcala([1, 2, 3, 4], 2))
yaz(sozluk_filtrele({'a': 1, 'b': 3}, islev(k, v) -> v > 2))
yaz(metin_sol_doldur('7', 3, '0'))
```

| Ne yapmak istiyorsun | Yaz |
|---|---|
| Ekrana yaz | `yaz('Merhaba')` |
| Kullanıcıdan al | `ad = sor('Adın? ')` |
| Sayıya çevir | `n = sayi(sor('Sayı: '))` |
| Değişken | `x = 5`, `x += 1` |
| Metin içi ifade | `yaz('x iki katı: {x * 2}')` |
| Koşul | `eger x > 3` … `degilse eger` … `degilse` … `bitti` |
| Sabit sayıda tekrar | `tekrar 3 kez` … `bitti` |
| Listede dolaş | `her eleman icinde liste` … `bitti` |
| Koşul sürdükçe | `iken x < 10` … `bitti` |
| Liste | `[1, 2, 3]`, `ekle(l, 4)`, `l[0]`, `l[-1]` |
| Sözlük | `{'ad': 'Ali'}`, `s['ad']`, `anahtarlar(s)` |
| İşlev | `islev topla(a, b)` … `dondur a + b` … `bitti` |
| Varsayılan parametre | `islev selam(ad='Dünya')` … `bitti` |
| Adsız işlev | `islev(x) -> x * 2` |
| Dilimleme | `liste[1:3]`, `metin[:4]` |
| Çok satırlı metin | `'''ilk satır` … `ikinci satır'''` |
| Hata yakala | `dene` … `yakala h` … `bitti` |
| Eklenti yükle | `eklenti matematik` |
| Yorum | `# bu bir yorumdur` |

Mantık işleçleri `ve`, `veya`, `degil`; sabitler `dogru`, `yanlis`, `bos`. Türkçe karakterli yazımlar da kabul edilir (`eğer`, `işlev`, `değilse`).

### Eklentiler

| Eklenti | İçerik |
|---|---|
| `matematik` | `pi`, `e`, `karekok`, `sin`, `cos`, `tan`, `log`, `taban`, `tavan`, `faktoriyel` |
| `rastgele` | `rastgele(a, b)`, `sec(liste)`, `karistir(liste)` |
| `dosya` | `dosya_oku`, `dosya_yaz`, `dosya_ekle`, `dosya_var_mi`, `dosya_sil` |
| `zaman` | `simdi`, `bekle`, `tarih`, `saat` |
| `json` | `json_coz`, `json_yap` |
| `ag` | `ag_getir`, `ag_indir` |
| `sistem` | `isletim_sistemi`, `ortam_degiskeni`, `argumanlar`, `komut_calistir` |
| `duzenli` | `eslesir_mi`, `eslesen`, `tumunu_bul`, `desen_degistir` |
| `basit3d` | Basit3D 3B sahneleri, temel şekiller, animasyon ve vektör hesabı |
| `grafik` | Geometri hesapları, mesafe, üçgen ve çokgen alanı |

Basit3D örneği ve kurulum adımları için [docs/basit3d.md](docs/basit3d.md) dosyasına bakın.
3B pencere motoru `python -m pip install -r basit3d-gereksinimler.txt` komutuyla kurulur.
`.basit3d` dosyaları `python basit3d.py dosya.basit3d` komutuyla çalıştırılır.

Etkileşimli modda `yardim` veya `yardim()` yazınca kapsamlı yardım açılır. Bir işlevi
`yardim('ad')` ile inceleyebilirsin. Masaüstü IDE için `basit --ide` komutunu kullan;
editörde Ctrl+S kaydeder, F5 çalıştırır.

## Hata kodları

Her hata bir kod ile birlikte verilir, örneğin `Hata (satır 2, BAS301): İndeks sınır dışında`.

| Kod | Anlamı |
|---|---|
| BAS101 | Blok `bitti` ile kapatılmamış |
| BAS102 | Beklenen simge yok |
| BAS103 | Yanlış yerde simge |
| BAS104 | Tanınmayan karakter |
| BAS105 | Metin tırnağı kapanmamış |
| BAS201 | Tanımsız değişken/işlev veya eklenti eksik |
| BAS301 | Liste veya metin indeksi sınır dışında |
| BAS302 | Sıfıra bölme |
| BAS401 | Tür hatası (ör. metin ile sayı çıkarılması) |
| BAS402 | Değer sayıya çevrilemedi |
| BAS403 | İşleve yanlış sayıda değer verildi |
| BAS404 | Bu işlem yalnızca belirli türlerle yapılabilir |
| BAS501 | Eklenti hatası |
| BAS601 | Çok derin özyineleme (sonsuz özyineleme olabilir) |
| BAS999 | Genel hata (`firlat` ile üretilen hatalar) |

## Editör desteği (VS Code)

`editor/vscode/` klasörü, `.basit` ve `.basit3d` dosyaları için renklendirme, kırmızı hata işaretleri, kod parçacıkları ve `Ctrl+F5` ile çalıştırma sağlayan bir VS Code eklentisi içerir. Kurulum için [editor/vscode/README.md](editor/vscode/README.md) dosyasına bakın.

## Basit IDE

`python basit.py --ide` komutu küçük masaüstü editörünü açar. Windows kurulumundan sonra Başlat menüsünde **Basit IDE** kısayolu bulunur. Renkli kod editörü, satır numaraları, sözdizimi denetimi, F5 ile çalıştırma, girdi/çıktı paneli, hızlı başlangıç örnekleri, konu konu yardım ve resmi paket indirme bağlantıları içerir. İsteğe bağlı Vim kipinde temel gezinme ve `:w`, `:q`, `:wq` komutları vardır.

Eklenti, Python kurulu olmasa da çalışacak şekilde tasarlandı: programın kendisi tek bir çalıştırılabilir dosyaya paketlenebilir (aşağıya bak).

## Python'sız çalıştırılabilir dosya

Basit'i Python kurmayan bilgisayarlarda da çalıştırmak için tek dosyaya paketleyebilirsin:

```
pip install pyinstaller -r basit3d-gereksinimler.txt
python build/derle.py            # basit-win.exe / basit-macos / basit-linux üretir
python build/derle.py --vsix     # ayrıca kurulabilir VS Code paketi üretir (Node.js gerekir)
python build/derle.py --kurulum  # ayrıca Windows tek-tık kurulum (.exe) üretir (Inno Setup gerekir)
```

Çalıştırıcı Panda3D'yi de içerdiğinden Basit3D sahneleri yayımlanan paketlerde çalışır.
Panda3D'nin BSD lisansı kurulum klasöründe ve VS Code paketinin `bin/` klasöründe bulunur.

Dosya `editor/vscode/bin/` klasörüne konur ve eklenti onu kullanır. Her işletim sistemi kendi dosyasını ister, bu yüzden derlemeyi hedef sistemde yapman gerekir.

Hata denetimi `--lint` modunu kullanır. Bu mod yalnızca sözdizimi hatalarını bulur, çalışma zamanı hataları için programı çalıştırmak gerekir.

## Projenin yapısı

```
basit/
├── basit.py              giriş noktası: python basit.py program.basit
├── basit_ide.pyw         Windows için konsolsuz IDE başlangıcı
├── basit/                dilin kaynak kodu
│   ├── hata.py           hata sınıfı ve hata kodları
│   ├── lexer.py          kaynak kodu token'lara ayırır
│   ├── ayristirici.py    token'lardan sözdizim ağacı (AST) kurar
│   ├── degerler.py       değer türleri, gösterim ve işleçler
│   ├── cekirdek.py       her programda hazır işlevler
│   ├── eklenti.py        eklenti sistemi (Eklenti sınıfı, yükleyici)
│   ├── eklentiler/       yerleşik eklentiler: matematik, rastgele, dosya, zaman,
│   │                     json, ag, sistem ve duzenli
│   ├── yorumlayici.py    AST'yi çalıştırır
│   ├── cli.py            dosya çalıştırma, etkileşimli mod ve komutlar
│   ├── ide.py            masaüstü editörü, konsol ve paket sayfası
│   └── yardim.py         konu konu çevrimdışı yardım içeriği
├── ornekler/             hazır programlar (01'den 09'a, eklenti_ornegi/)
├── taslak/               kendi programın için boş şablon
├── docs/temel-kitap.md   kısa başlangıç kitabı
├── testler/              otomatik testler
├── editor/vscode/        VS Code eklentisi
└── CONTRIBUTING.md       eklenti yazma ve katkı kılavuzu
```

Dil mimarisi kısaca: kaynak kod **lexer** ile token'lara, **ayristirici** ile ağaca (AST) dönüşür ve **yorumlayici** ağacı çalıştırır. `eval` kullanılmaz.

## Testler

```
python -m unittest discover -s testler -v
```

Testler dilin temel işlemlerini, hata kodlarını, `--lint` çıktısını ve tüm örnek dosyaların sözdizimini denetler.

## Katkı ve eklentiler

Kendi eklentini yazmak ve katkıda bulunmak için [CONTRIBUTING.md](CONTRIBUTING.md) dosyasına bak. Proje klasöründeki `eklentiler/` dizinine koyduğun bir eklenti, çekirdeğe dokunmadan `eklenti ad` ile kullanılabilir.

Proje eklentileri Python kodudur ve çalıştırıldığında bilgisayarındaki izinlerle işlem yapabilir. Yalnızca güvendiğin kaynaklardan eklenti kullan. Eklentiler çekirdek işlevleri veya programındaki mevcut adları ezemez.

## Lisans

MIT. Ayrıntılar için [LICENSE](LICENSE) dosyasına bak.
