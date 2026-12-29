# Nesne Depolama Simülatörü
Nurgül Eylül Koca · BGP 215 · Konu 3

Aynı anahtara yeni içerik yüklerken eski dosyayı nasıl koruruz? Bir bucket içindeki her anahtar için ayrı sürümler tutulur. Örnek veri bu proje için üretilen iki kısa metindir. [Örnekler ve tam komut kaydı](outputs/komutlar.md) · [Nesne depolama kavramları](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html)

## Çalıştırma
Python 3.12 ile denendi. Harici paket gerekmez. GitHub klasöründe PowerShell açın. Boş çalışma dizininde bir kez çalıştırın.

~~~powershell
[IO.File]::WriteAllText("$PWD/1.txt","Merhaba")
[IO.File]::WriteAllText("$PWD/2.txt","Merhaba Eylul")
py depo.py olustur ders
py depo.py yukle ders not.txt 1.txt
py depo.py yukle ders not.txt 2.txt
py depo.py liste ders
py depo.py sil ders not.txt
py depo.py cop ders
py depo.py geri ders not.txt
py depo.py indir ders not.txt eski.txt --surum 1
py depo.py indir ders not.txt yeni.txt
~~~

Windows dışında py yerine python3 kullanılabilir. Canlı dizin veri/dizin.json dosyasıdır. outputs altında testte oluşan [dizin kopyası](outputs/dizin.json) ve komut kaydı bulunur. Yeniden çalıştırmada tarih değişir. İndirme hedefi yeni bir dosya olmalıdır.

|Anahtar|Sürüm|Bayt|SHA-256 başlangıcı|
|---|---:|---:|---|
|not.txt|1|7|7fdc9f47|
|not.txt|2|13|e8c63587|

## Üç depolama modeli
- Dosya depolama klasör ve yol kullanır. Örnek olarak paylaşılan ağ klasöründeki ders/not.txt verilebilir.
- Blok depolama diski adresli parçalara ayırır. Sanal makinenin veri diski buna örnektir.
- Nesne depolama bir anahtar ile içeriği ve üst veriyi bulur. Örneğin fotoğraf arşivinde bir görselin eski sürümü indirilebilir.

## Akış şeması
~~~mermaid
flowchart TD
 A[Komut ve ad kontrolü] --> B{İşlem}
 B --> C[Bucket oluştur]
 B --> D[Yükle ve sürüm numarası ver]
 D --> E[Boyut ve SHA-256 hesapla]
 B --> F[Sil veya geri al]
 C --> G[JSON dizinini güncelle]
 E --> G
 F --> G
 B --> H[Aktif veya silinmiş kayıtları listele]
 B --> I[Sürüm seç ve özeti karşılaştır]
 I --> J{Eşleşiyor mu?}
 J -->|Evet| K[Yeni hedefe yaz]
 J -->|Hayır| L[Hata ver]
~~~

## Sınırlar
1. Tek kullanıcı içindir. Eşzamanlı yazma kilidi yoktur.
2. Dosya belleğe bütünüyle alınır.
3. Çöp kutusu ve eski sürümler disk alanı tüketir.
4. Yerel bir simülasyondur. Ağ, yetkilendirme ve yedekleme yoktur. Adlar küçük harfe dönüşür.

## Otomatik testler

Proje klasöründe `py test_depo.py` komutunu çalıştırın. Linux veya macOS üzerinde `python3 test_depo.py` kullanabilirsiniz.

Üç test geçici klasörlerde çalışır. İlk test eski ve güncel sürümlerin içeriğini karşılaştırır. İkinci test silme, çöp kutusu ve geri alma işlemlerini denetler. Son test aynı boyuttaki farklı bir içeriğin indirilmesini engelleyen SHA-256 kontrolünü sınar. Başarılı çalıştırmada terminalde `OK` görünür.
