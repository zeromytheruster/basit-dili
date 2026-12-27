// Basit dili için otomatik tamamlama ve hover (üzerine gelince açıklama) verileri.

const ANAHTARLAR = {
  eger: "Koşul bloğu başlatır: `eger kosul ... bitti`",
  degilse: "Koşul sağlanmazsa çalışacak dal",
  iken: "Koşul doğru olduğu sürece döngü çalıştırır",
  her: "Liste, metin veya sözlük üzerinde döner: `her x icinde liste`",
  icinde: "`her` döngüsünde kaynak belirtir",
  tekrar: "Belirtilen sayıda tekrarlar: `tekrar 5 kez`",
  kez: "`tekrar` döngüsü sonu belirteci",
  islev: "Yeni işlev tanımlar: `islev ad(a, b) ... bitti`",
  dondur: "İşlevden değer döndürür",
  dur: "İçinde bulunduğu döngüyü sonlandırır",
  devam: "Döngünün bir sonraki adımına geçer",
  bitti: "Açık bloğu kapatır",
  ve: "Mantıksal VE işleci",
  veya: "Mantıksal VEYA işleci",
  degil: "Mantıksal DEĞİL işleci",
  dogru: "Mantıksal doğru değeri",
  yanlis: "Mantıksal yanlış değeri",
  bos: "Boş (yok) değer",
  eklenti: "Yerleşik veya proje eklentisi yükler: `eklenti matematik`",
  ice_aktar: "Başka bir `.basit` dosyasını içe aktarır: `ice_aktar 'yardimci.basit'`",
  dene: "Hata yakalama bloğu başlatır",
  yakala: "Oluşan hatayı yakalar: `yakala h`",
};

const ISLEVLER = {
  ...require("./yeni_islevler.json"),
  liste_map: ["liste_map(liste, islev)", "Her elemana işlevi uygular."],
  liste_filtrele: ["liste_filtrele(liste, islev)", "İşlevin doğru bulduğu elemanları seçer."],
  liste_ortalama: ["liste_ortalama(liste)", "Sayı listesinin ortalamasını verir."],
  liste_bitir: ["liste_bitir(liste, sayi)", "Son sayi elemanı verir."],
  mesafe: ["mesafe(x1, y1, x2, y2) (grafik)", "İki nokta arasındaki mesafeyi verir."],
  ucgen: ["ucgen(x1, y1, x2, y2, x3, y3) (grafik)", "Üçgenin alanını hesaplar."],
  pik: ["pik(noktalar) (grafik)", "Çokgenin alanını hesaplar."],
  // Çekirdek
  yaz: ["yaz(...)", "Değerleri boşlukla ayırıp ekrana yazar, sonunda satır sonu koyar."],
  yaz_bitisik: ["yaz_bitisik(...)", "Değerleri ekrana yazar, sonunda satır sonu koymaz."],
  sor: ["sor(soru='')", "Ekrana soru yazar ve kullanıcının girdiğini metin olarak verir."],
  sayi: ["sayi(x)", "Metni ya da değeri sayıya çevirir. Virgüllü yazımı da kabul eder (4,5)."],
  tamsayi: ["tamsayi(x)", "Değeri tam sayıya çevirir, ondalık kısmı atar."],
  metin: ["metin(x)", "Değeri metne çevirir."],
  tur: ["tur(x)", "Değerin türünü verir: sayi, metin, mantik, liste, sozluk, bos, islev."],
  firlat: ["firlat(mesaj)", "Verilen mesajla bir hata üretir. `dene/yakala` ile yakalanabilir."],
  uzunluk: ["uzunluk(x)", "Metin, liste ya da sözlüğün eleman sayısını verir."],
  ekle: ["ekle(liste, x)", "Listenin sonuna bir eleman ekler."],
  sil: ["sil(kap, anahtar)", "Listeden sıradaki elemanı ya da sözlükten anahtarı siler, silineni verir."],
  al: ["al(kap, anahtar, varsayilan=bos)", "Liste ya da sözlükten eleman alır. Bulunamazsa üçüncü değeri verir."],
  anahtarlar: ["anahtarlar(sozluk)", "Sözlüğün anahtarlarını liste olarak verir."],
  degerler: ["degerler(sozluk)", "Sözlüğün değerlerini liste olarak verir."],
  icerir: ["icerir(kap, x)", "Metin, liste ya da sözlükte bir değerin olup olmadığını söyler."],
  aralik: ["aralik(bas, son, adim=1)", "Sayı dizisi üretir: `aralik(n)`, `aralik(a, b)`, `aralik(a, b, adim)`."],
  sirala: ["sirala(liste)", "Listenin küçükten büyüğe sıralanmış kopyasını verir."],
  ters: ["ters(x)", "Metin ya da listenin ters çevrilmiş kopyasını verir."],
  dilim: ["dilim(x, baslangic, bitis)", "Metin ya da listenin parçasını alır."],
  donustur: ["donustur(liste, islev)", "Listedeki her elemana işlevi uygular, sonuçların listesini verir."],
  suz: ["suz(liste, islev)", "Listeden işlevin doğru döndürdüğü elemanları seçer."],
  indirge: ["indirge(liste, islev, baslangic)", "Listeyi tek değere indirir."],
  mutlak: ["mutlak(x)", "Sayının mutlak değerini verir."],
  yuvarla: ["yuvarla(x, n=0)", "Sayıyı n ondalık basamağa yuvarlar."],
  enbuyuk: ["enbuyuk(...)", "Verilen değerlerin ya da listenin en büyüğünü verir."],
  enkucuk: ["enkucuk(...)", "Verilen değerlerin ya da listenin en küçüğünü verir."],
  toplam: ["toplam(liste)", "Sayı listesinin toplamını verir."],
  birlestir: ["birlestir(liste, ayirac='')", "Listedeki değerleri verilen ayırıcıyla birleştirip metin yapar."],
  bol: ["bol(metin, ayirac=' ')", "Metni ayırıcıya göre parçalara böler. Ayırıcı boşsa harflere böler."],
  degistir: ["degistir(metin, eski, yeni)", "Metinde bir parçayı başka bir parçayla değiştirir."],
  kirp: ["kirp(metin)", "Metnin başındaki ve sonundaki boşlukları siler."],
  baslar_mi: ["baslar_mi(metin, on)", "Metin verilen parçayla başlıyor mu?"],
  biter_mi: ["biter_mi(metin, son)", "Metin verilen parçayla bitiyor mu?"],
  bul: ["bul(metin, alt)", "Metinde parçanın konumunu verir, bulunamazsa -1."],
  buyuk_harf: ["buyuk_harf(metin)", "Metni büyük harfe çevirir (Türkçe i/ı kuralına uyar)."],
  kucuk_harf: ["kucuk_harf(metin)", "Metni küçük harfe çevirir (Türkçe I/İ kuralına uyar)."],
  yardim: ["yardim(ad=bos)", "Bir işlevin ya da eklentinin ne yaptığını gösterir."],

  // matematik eklentisi
  pi: ["pi (matematik)", "Pi sayısı (3.14159...)"],
  e: ["e (matematik)", "Euler sayısı (2.71828...)"],
  karekok: ["karekok(x) (matematik)", "Bir sayının karekökünü alır."],
  sin: ["sin(x) (matematik)", "Sinüs (radyan cinsinden)."],
  cos: ["cos(x) (matematik)", "Kosinüs (radyan cinsinden)."],
  tan: ["tan(x) (matematik)", "Tanjant (radyan cinsinden)."],
  log: ["log(x, taban=e) (matematik)", "Logaritma hesaplar."],
  taban: ["taban(x) (matematik)", "Sayıyı aşağı yuvarlar (tam sayı)."],
  tavan: ["tavan(x) (matematik)", "Sayıyı yukarı yuvarlar (tam sayı)."],
  faktoriyel: ["faktoriyel(n) (matematik)", "Negatif olmayan tam sayının faktöriyelini verir."],

  // rastgele eklentisi
  rastgele: ["rastgele(a, b) (rastgele)", "a ile b arasında (ikisi dahil) rastgele tam sayı verir."],
  sec: ["sec(liste) (rastgele)", "Listeden rastgele bir eleman seçer."],
  karistir: ["karistir(liste) (rastgele)", "Listenin karıştırılmış bir kopyasını verir."],

  // dosya eklentisi
  dosya_oku: ["dosya_oku(yol) (dosya)", "Dosyanın tüm içeriğini metin olarak verir."],
  dosya_yaz: ["dosya_yaz(yol, metin) (dosya)", "Dosyaya metni yazar (üzerine yazar)."],
  dosya_ekle: ["dosya_ekle(yol, metin) (dosya)", "Metni dosyanın sonuna ekler."],
  dosya_var_mi: ["dosya_var_mi(yol) (dosya)", "Dosya var mı? `dogru` ya da `yanlis` verir."],
  dosya_sil: ["dosya_sil(yol) (dosya)", "Dosyayı siler."],

  // zaman eklentisi
  simdi: ["simdi() (zaman)", "Şu anki zamanı saniye cinsinden verir."],
  bekle: ["bekle(saniye) (zaman)", "Belirtilen saniye kadar bekler."],
  tarih: ["tarih() (zaman)", "Bugünün tarihini gün.ay.yıl biçiminde verir."],
  saat: ["saat() (zaman)", "Şu anki saati saat:dakika:saniye biçiminde verir."],

  // json eklentisi
  json_coz: ["json_coz(metin) (json)", "JSON metnini Basit sözlük veya listesine çevirir."],
  json_yap: ["json_yap(deger, girinti=bos) (json)", "Basit değerini JSON metnine çevirir."],

  // ag eklentisi
  ag_getir: ["ag_getir(url, zaman_asimi=10) (ag)", "Verilen URL adresinden metin içeriğini getirir (HTTP GET)."],
  ag_indir: ["ag_indir(url, yol) (ag)", "Verilen URL adresindeki dosyayı belirtilen yola indirir."],

  // sistem eklentisi
  isletim_sistemi: ["isletim_sistemi() (sistem)", "Çalışılan işletim sisteminin adını verir (win32, linux, darwin)."],
  ortam_degiskeni: ["ortam_degiskeni(ad, varsayilan=bos) (sistem)", "Ortam değişkeninin değerini verir."],
  argumanlar: ["argumanlar() (sistem)", "Komut satırından verilen argümanları liste olarak verir."],
  komut_calistir: ["komut_calistir(komut) (sistem)", "Sistem komutu çalıştırır; kod, cikti ve hata içeren sözlük verir."],

  // basit3d eklentisi
  sahne: ["sahne(baslik, genislik, yukseklik, arka_plan)", "3B pencere ve arka planını ayarlar (basit3d)."],
  kutu: ["kutu(ad, x, y, z, renk, en, yukseklik, derinlik)", "3B kutu oluşturur (basit3d)."],
  kure: ["kure(ad, x, y, z, renk, boyut)", "3B küre oluşturur (basit3d)."],
  zemin: ["zemin(ad, y, boyut, renk)", "Yatay sahne zemini oluşturur (basit3d)."],
  konum: ["konum(ad, x, y, z)", "3B nesnenin konumunu ayarlar (basit3d)."],
  donus: ["donus(ad, x, y, z)", "3B nesnenin dönüşünü dereceyle ayarlar (basit3d)."],
  olcek: ["olcek(ad, x, y, z)", "3B nesnenin boyutunu ayarlar (basit3d)."],
  animasyon: ["animasyon(ad, ozellik, x, y, z, saniye)", "Nesneyi konum, dönüş veya ölçü hedefinde canlandırır (basit3d)."],
  vektor_uzunlugu: ["vektor_uzunlugu(x, y, z)", "3B vektör uzunluğunu hesaplar (basit3d)."],
  mesafe3: ["mesafe3(x1, y1, z1, x2, y2, z2)", "İki 3B nokta arasındaki uzaklığı verir (basit3d)."],
  basit3d_oynat: ["basit3d_oynat()", "Sahne penceresini açar (basit3d)."],

  // duzenli eklentisi
  eslesir_mi: ["eslesir_mi(desen, metin) (duzenli)", "Desenin metnin içinde geçip geçmediğini söyler."],
  eslesen: ["eslesen(desen, metin) (duzenli)", "Metinde desene uyan ilk parçayı verir, yoksa bos döndürür."],
  tumunu_bul: ["tumunu_bul(desen, metin) (duzenli)", "Metinde desene uyan tüm parçaları liste olarak verir."],
  desen_degistir: ["desen_degistir(desen, yeni, metin) (duzenli)", "Metinde desene uyan tüm parçaları yeni metinle değiştirir."],
};

module.exports = { ANAHTARLAR, ISLEVLER };
