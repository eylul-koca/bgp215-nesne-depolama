# Komut kaydı

1.txt = Merhaba, 2.txt = Merhaba Eylul (UTF-8, satır sonu yok)

~~~text
> py depo.py olustur ders
Bucket oluşturuldu: ders
> py depo.py yukle ders not.txt 1.txt
not.txt yüklendi, sürüm 1
> py depo.py yukle ders not.txt 2.txt
not.txt yüklendi, sürüm 2
> py depo.py liste ders
not.txt v1 7 bayt 7fdc9f47
not.txt v2 13 bayt e8c63587
> py depo.py sil ders not.txt
not.txt çöpte
> py depo.py liste ders
(boş liste)
> py depo.py cop ders
not.txt v1 7 bayt 7fdc9f47
not.txt v2 13 bayt e8c63587
> py depo.py indir ders not.txt yok.txt
depo.py: error: Nesne çöpte.
> py depo.py geri ders not.txt
not.txt aktif
> py depo.py indir ders not.txt eski.txt --surum 1
not.txt indirildi, sürüm 1
> py depo.py indir ders not.txt yeni.txt
not.txt indirildi, sürüm 2
> py depo.py indir ders not.txt eski.txt
depo.py: error: [Errno 17] File exists: 'eski.txt'
> py depo.py indir ders not.txt hata.txt --surum 0
depo.py: error: Sürüm yok.
> py depo.py olustur ../dis
depo.py: error: Geçersiz ad. Harf, sayı, alt çizgi, tire ve nokta kullanın.
> py depo.py liste eksik
depo.py: error: Bucket yok.
> py depo.py yukle ders a yok.txt
depo.py: error: [Errno 2] No such file or directory: 'yok.txt'
> py depo.py olustur ders
depo.py: error: Bucket zaten var.
~~~
