"""Tek kullanıcılı yerel nesne deposu. Yardım için depo.py -h."""
import argparse
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path

KOK = Path("veri")
DIZIN = KOK / "dizin.json"
OZET = 8


def kontrol(ad):
    if not re.fullmatch(r"[\w-][\w.-]*", ad) or ad.endswith("."):
        raise ValueError("Geçersiz ad. Harf, sayı, alt çizgi, tire ve nokta kullanın.")
    return ad


def kaydet(veri):
    gecici = DIZIN.with_suffix(".tmp")
    gecici.write_text(json.dumps(veri, ensure_ascii=False, indent=2), encoding="utf8")
    gecici.replace(DIZIN)


def calistir(a):
    KOK.mkdir(exist_ok=True)
    veri = json.loads(DIZIN.read_text(encoding="utf8")) if DIZIN.exists() else {}
    bucket = kontrol(a.bucket.lower())
    yol = KOK / bucket
    if a.islem == "olustur":
        if bucket in veri:
            raise ValueError("Bucket zaten var.")
        yol.mkdir()
        veri[bucket] = {}
        kaydet(veri)
        print("Bucket oluşturuldu:", bucket)
        return
    if bucket not in veri:
        raise ValueError("Bucket yok.")
    nesneler = veri[bucket]

    if a.islem in ("liste", "cop"):
        for ad, nesne in nesneler.items():
            if nesne["silindi"] == (a.islem == "cop"):
                for s in nesne["surumler"]:
                    print(ad, "v" + str(s["surum"]), s["boyut"], "bayt", s["hash"][:OZET])
        return

    ad = kontrol(a.ad.lower())
    if a.islem == "yukle":
        icerik = Path(a.dosya).read_bytes()
        nesne = nesneler.setdefault(ad, {"silindi": False, "surumler": []})
        if nesne["silindi"]:
            raise ValueError("Önce geri al.")
        no = len(nesne["surumler"]) + 1
        with (yol / f"{ad}.v{no}").open("xb") as f:
            f.write(icerik)
        nesne["surumler"].append({
            "ad": ad, "boyut": len(icerik), "hash": hashlib.sha256(icerik).hexdigest(),
            "tarih": datetime.now().astimezone().isoformat(), "surum": no
        })
        kaydet(veri)
        print(ad, "yüklendi, sürüm", no)
        return

    if ad not in nesneler:
        raise ValueError("Nesne yok.")
    nesne = nesneler[ad]
    if a.islem in ("sil", "geri"):
        nesne["silindi"] = a.islem == "sil"
        kaydet(veri)
        print(ad, "çöpte" if nesne["silindi"] else "aktif")
        return

    if nesne["silindi"]:
        raise ValueError("Nesne çöpte.")
    surumler = nesne["surumler"]
    no = a.surum if a.surum is not None else len(surumler)
    if not 1 <= no <= len(surumler):
        raise ValueError("Sürüm yok.")
    icerik = (yol / f"{ad}.v{no}").read_bytes()
    if hashlib.sha256(icerik).hexdigest() != surumler[no-1]["hash"]:
        raise ValueError("İçerik değişmiş.")
    with Path(a.hedef).open("xb") as f:
        f.write(icerik)
    print(ad, "indirildi, sürüm", no)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    komutlar = parser.add_subparsers(dest="islem", required=True)
    for isim in ["olustur", "liste", "cop", "yukle", "sil", "geri", "indir"]:
        komut = komutlar.add_parser(isim)
        komut.add_argument("bucket")
        if isim in ("yukle", "sil", "geri", "indir"):
            komut.add_argument("ad")
        if isim == "yukle":
            komut.add_argument("dosya")
        if isim == "indir":
            komut.add_argument("hedef")
            komut.add_argument("--surum", type=int)
    try:
        calistir(parser.parse_args())
    except (ValueError, OSError) as hata:
        parser.error(str(hata))
