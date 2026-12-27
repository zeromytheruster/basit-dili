"""Kullanıcılar için çevrimdışı, konu başlıklarına ayrılmış Basit yardım metni."""

KONULAR = {
    "baslangic": """HIZLI BAŞLANGIÇ

1. Bir metin düzenleyicide yeni dosya aç ve ilk_program.basit adıyla kaydet.
2. Şu satırları yaz:

    isim = sor('Adın ne? ')
    yaz('Merhaba {isim}!')

3. Terminalde dosyanın olduğu klasöre geç ve çalıştır:

    basit ilk_program.basit

Basit IDE içinden F5 ile çalıştırabilir, sol menüdeki Hızlı Başlangıç düğmesiyle
hazır bir program oluşturabilirsin.""",
    "komutlar": """KOMUT SATIRI

    basit dosya.basit       Bir programı çalıştırır
    basit                   Etkileşimli konsolu açar
    basit --yardim          Bu yardım sayfasını gösterir
    basit --surum           Kurulu sürümü gösterir
    basit --guncelle        Yeni sürümü arar ve günceller
    basit --ide             Basit IDE'yi açar
    basit --lint dosya      Sözdizimini çalıştırmadan denetler

Etkileşimli modda ide yazarak editörü aç, kapatınca konsola dön. Konsoldan cik
yazarak çıkabilirsin. IDE kısayolları: Ctrl+N yeni,
Ctrl+O aç, Ctrl+S kaydet, F5 çalıştır, Ctrl+F bul.""",
    "dil": """DİLİN TEMELLERİ

Değişken:       ad = 'Ada'          sayı = 4
Ekrana yaz:     yaz('Merhaba')
Girdi al:       cevap = sor('Adın? ')
Koşul:          eger sayı > 2 ... degilse ... bitti
Tekrar:         tekrar 3 kez ... bitti
Liste:          sayilar = [2, 4, 6]
Sözlük:         kisi = {'ad': 'Ada'}
İşlev:          islev iki_kat(x) / dondur x * 2 / bitti
Yorum:          # açıklama satırı

Bloklar bitti ile kapatılır. Türkçe karakterli anahtar kelimeler de kabul edilir.
Örnekler için ornekler/ klasörüne, tam anlatım için docs/temel-kitap.md dosyasına bak.""",
    "veri": """DEĞERLER VE İŞLEMLER

Sayılar:  +  -  *  /  //  %  **
Karşılaştırma: ==  !=  <  >  <=  >=
Mantık: ve  veya  degil
Mantık sabitleri: dogru  yanlis
Boş değer: bos
Listeler sıfırdan başlayan indis kullanır: renkler[0]. Son eleman için renkler[-1].
Sözlükte anahtar kullanılır: kisi['ad'].
Metin içinde değer göstermek için: yaz('Merhaba {isim}!')""",
    "islevler": """İŞLEVLER VE HATA YAKALAMA

islev selamla(ad='Dünya')
    yaz('Merhaba {ad}!')
bitti

sonuc = selamla()

Bir işlevin ayrıntısı: yardim('yaz')
Hata kodları: BAS101 sözdizimi/blok, BAS201 tanımsız ad, BAS301 indis,
BAS302 sıfıra bölme, BAS401 tür/işlem, BAS501 eklenti, BAS601 özyineleme.
Hata mesajındaki satır numarasını ve BAS kodunu yardım ararken kullan.""",
    "eklentiler": """EKLENTİLER VE PAKETLER

Programda eklenti kullanmak için önce yükle:

    eklenti matematik
    yaz(karekok(81))

Yerleşik eklentiler: ag, basit3d, dosya, duzenli, grafik, json, matematik, rastgele, sistem, zaman.
Grafik eklentisi mesafe, ucgen, pik ve diğer geometri hesaplarını sağlar.
Liste işlevleri çekirdekte hazırdır. Örneğin liste_map(liste, islev),
liste_filtrele(liste, islev) ve liste_ortalama(liste) kullanabilirsin.
liste_parcala(liste, boyut), liste_duz(liste), liste_sirala_ile(liste, islev),
sozluk_birlestir(a, b), sozluk_filtrele(s, islev) ve sozluk_oge(s) de hazırdır.
metin_normalize(metin), metin_tekrarla(metin, sayi) ve
metin_sol_doldur(metin, uzunluk, dolgu) metin işlemleri sağlar.
İşlev listesi: yardim('matematik') gibi eklenti adını ver.
ag_getir(url) yanıtı 16 MiB, ag_indir(url, yol) dosyayı 512 MiB ile sınırlar;
ikisi de en_fazla_boyut parametresiyle daha düşük bir sınır alabilir.

Proje eklentileri, programın yanında eklentiler/ad.py dosyası olarak bulunur.
Python eklentileri bilgisayarında kod çalıştırır; yalnızca güvendiğin kaynaktan ekle.
Eklenti mevcut işlev veya değişken adlarını sessizce ezemez. sistem eklentisindeki
komut_calistir(komut, zaman_asimi=30) kabuk komutu çalıştırır; yalnızca güvendiğin
komutları kullan ve süreyi saniye cinsinden belirt. Çıktı akışları ayrı ayrı 1 MiB ile sınırlıdır.
IDE'deki Paketler sayfasından resmi Basit ve VS Code paketlerine ulaşabilirsin.""",
    "ide": """BASİT IDE

basit --ide komutuyla editörü aç. Dosyayı aç/kaydet, F5 ile çalıştır.
Program çıktısı ve sor() girdileri alt bölümde görünür. Paketler sayfası resmi
indirme bağlantılarını, Yardım sayfası dil rehberini açar.

Kısayollar: Ctrl+N yeni, Ctrl+O aç, Ctrl+S kaydet, Ctrl+F bul, F5 çalıştır.
İsteğe bağlı Vim kipinde Esc normal kipi, i yazma kipini açar; :w kaydeder,
:q çıkar, :wq kaydedip çıkar.""",
    "basit3d": """BASİT3D

3B sahne örneği: ornekler/basit3d_ilk_sahne.basit3d
Çalıştır: python basit3d.py ornekler/basit3d_ilk_sahne.basit3d
Şekiller: kutu(...), kure(...), zemin(...)
Dönüşüm: konum(...), donus(...), olcek(...)
Animasyon: animasyon(ad, 'konum'|'donus'|'olcek', x, y, z, saniye)
Matematik: vektor_uzunlugu(x, y, z), mesafe3(x1, y1, z1, x2, y2, z2)
Sahne penceresini aç: basit3d_oynat()

Pencere motoru için Python 3.12–3.14 ve Panda3D gerekir:
python -m pip install -r basit3d-gereksinimler.txt
Ayrıntılı başvuru: docs/basit3d.md. Bu ilk sürümde tuş girdisi ve çarpışma yok.""",
}


def yardim_metni(konu=None):
    """Bir yardım konusunu veya bütün konuları metin halinde verir."""
    if konu:
        turkce = str.maketrans({"ı": "i", "ş": "s", "ğ": "g", "ü": "u", "ö": "o", "ç": "c"})
        anahtar = str(konu).strip().lower().translate(turkce).replace(" ", "")
        for ad, metin in KONULAR.items():
            if ad == anahtar:
                return metin
        return None

    from basit.cekirdek import KAYIT
    from basit.eklentiler import YERLESIK
    from basit import __version__

    bolumler = [
        f"BASİT {__version__} — KULLANIM REHBERİ",
        "\nKONULAR\n" + "\n".join(f"  {ad:<14} {icerik.splitlines()[0]}" for ad, icerik in KONULAR.items()),
    ]
    bolumler.extend(KONULAR.values())
    bolumler.append("ÇEKİRDEK İŞLEVLER\n" + "\n".join(
        f"  {ad:<22} {KAYIT.belgeler.get(ad, '')}" for ad in sorted(KAYIT.belgeler)
    ))
    bolumler.append("YERLEŞİK EKLENTİLER\n" + "\n".join(
        f"  {ad:<12} {kayit.aciklama}" for ad, kayit in sorted(YERLESIK.items())
    ))
    bolumler.append("Bir işlevi ayrıntılı öğrenmek için yardim('islev_adi'), "
                    "bir eklentiyi öğrenmek için yardim('eklenti_adi') yaz.")
    return "\n\n".join(bolumler)


def yardim_yazdir(konu=None):
    """Yardım içeriğini terminale yazar; konu bilinmiyorsa ana rehberi gösterir."""
    metin = yardim_metni(konu)
    if metin is None:
        print(f"'{konu}' adlı yardım konusu bulunamadı. Konular: "
              + ", ".join(KONULAR))
    else:
        print(metin)
