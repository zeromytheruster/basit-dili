# Basit'e katkı ve eklenti yazma

Bu belge iki şeyi anlatıyor: Basit'e **eklenti** nasıl yazılır ve çekirdeğe **değişiklik** nasıl önerilir.

## Önce bilmen gerekenler

- Basit'in her işlevi bir **eklentinin** parçasıdır. Bir eklenti, adları işlevlere ve sabitlere bağlayan tek bir Python modülüdür.
- Çekirdek (`basit/cekirdek.py`) her programda hazırdır. Yeni bir şeyin çekirdeğe girmesi için gerçekten herkesin ihtiyacı olması gerekir. Çoğu zaman bir eklenti yeterlidir.
- Dil kullanıcıları için isimler kısa ve Türkçe olmalı. Bir işlevin adı, ne yaptığını anlatmalı.

## Eklenti nasıl yazılır

Bir eklenti şu dosya biçimindedir:

```python
from basit.eklenti import Eklenti

KAYIT = Eklenti("ad", "Eklentinin kısa açıklaması")

KAYIT.sabit("sabit_adi", 42, "Sabitin açıklaması")

@KAYIT.islev("islev_adi", "İşlevin tek cümlelik açıklaması")
def _islev(x):
    return x * 2
```

Kurallar:

1. **`KAYIT` zorunludur.** Modülde `KAYIT = Eklenti(...)` olmalı, yoksa Basit yüklemeyi reddeder.
2. **Her işlevin açıklaması olmalı.** `yardim('islev_adi')` bu açıklamayı gösterir.
3. **Hata için `BasitHata` kullan.** `from basit.hata import BasitHata` ve `raise BasitHata("Türkçe mesaj")`. Böylece kullanıcı satır numarasıyla birlikte düzgün bir hata görür.
4. **Yan etkisi olan işlevler açık olsun.** Dosya yazan ya da bekleyen işlevlerin adı bunu belli etsin (`dosya_yaz`, `bekle`).
5. **Python'un içine girme.** Basit kullanıcıları Python bilmez; işlevleri Basit değerleri (sayı, metin, liste, sözlük, mantık) üzerinde çalışacak şekilde tasarla.
6. **Adları ezme.** Eklenti içindeki işlev ve sabit adları geçerli, benzersiz adlar olmalı; programda veya çekirdekte zaten tanımlı bir adı eklentiyle değiştirme.
7. **Güven sınırını açıkla.** Eklenti Python kodu çalıştırır. Kabuk komutu veya ağ erişimi gibi yan etkileri varsa açıklamasında belirt; `sistem.komut_calistir` gibi kabuk çalıştıran işlevleri yalnızca güvenilir girdilerle kullan.

### Yerleşik bir eklenti ekleme

1. `basit/eklentiler/ad.py` dosyasını oluştur (yukarıdaki biçimde).
2. `basit/eklentiler/__init__.py` içindeki `YERLESIK` sözlüğüne ekle.
3. `testler/test_eklenti.py` içine en az bir test ekle.

### Proje eklentisi (kurulum gerektirmez)

Bir programın yanına `eklentiler/ad.py` koyarsan, programda `eklenti ad` ile yüklenir. Bu yol eklentiyi çekirdeğe eklemeden denemek için en hızlısıdır. Örnek: `ornekler/eklenti_ornegi/`.

Güvenlik notu: Eklenti Python kodu çalıştırır. Güvenmediğin bir eklentiyi çalıştırma.

## Katkı yapma

1. Depoyu çatalla (fork), yeni bir dal aç: `git checkout -b eklenti-adi`.
2. Değişikliğini yap ve testleri çalıştır:
   ```
   python -m unittest discover -s testler -v
   ```
   Tüm testler geçmeli.
3. Pull request açarken şunları yaz:
   - Eklenen işlevler ve ne işe yaradıkları,
   - Örnek bir kullanım (`.basit` kodu ve beklenen çıktı),
   - Mevcut bir işlevin davranışını değiştirip değiştirmediğin. Değiştiriyorsa bu bir kırıcı değişikliktir ve açıkça belirtilmelidir.

## Geriye uyumluluk

Yayınlanmış bir işlevin adı ya da davranışı değiştirilmez. Bir işlevin adını değiştirmek gerekirse eski ad bir sürüm boyunca çalışmaya devam eder ve kullanımdan kaldırılır (`yardim` bunu belirtir).
