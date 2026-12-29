"""Komutları geçici klasörde deneyerek gerçek verileri korur."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PROGRAM = Path(__file__).with_name("depo.py").resolve()


class DepoTesti(unittest.TestCase):
    def komut(self, *args, hata=None):
        sonuc = subprocess.run(
            [sys.executable, "-X", "utf8", str(PROGRAM), *args],
            cwd=self.klasor, capture_output=True, encoding="utf8"
        )
        if hata is None:
            self.assertEqual(sonuc.returncode, 0, sonuc.stderr)
        else:
            self.assertNotEqual(sonuc.returncode, 0)
            self.assertIn(hata, sonuc.stderr)
        return sonuc.stdout

    def setUp(self):
        gecici = tempfile.TemporaryDirectory()
        self.addCleanup(gecici.cleanup)
        self.klasor = Path(gecici.name)
        self.komut("olustur", "ders")
        for icerik in (b"ilk", b"son"):
            (self.klasor / "kaynak.txt").write_bytes(icerik)
            self.komut("yukle", "ders", "not.txt", "kaynak.txt")

    def test_surum_indirme(self):
        self.komut("indir", "ders", "not.txt", "eski.txt", "--surum", "1")
        self.komut("indir", "ders", "not.txt", "yeni.txt")
        self.assertEqual((self.klasor / "eski.txt").read_bytes(), b"ilk")
        self.assertEqual((self.klasor / "yeni.txt").read_bytes(), b"son")

    def test_silme_ve_geri_alma(self):
        liste = self.komut("liste", "ders")
        self.assertEqual(len(liste.splitlines()), 2)
        self.komut("sil", "ders", "not.txt")
        self.assertEqual(self.komut("liste", "ders"), "")
        self.assertEqual(self.komut("cop", "ders"), liste)
        self.komut("indir", "ders", "not.txt", "hedef.txt", hata="Nesne çöpte.")
        self.komut("geri", "ders", "not.txt")
        self.assertEqual(self.komut("cop", "ders"), "")
        self.assertEqual(self.komut("liste", "ders"), liste)
        self.komut("indir", "ders", "not.txt", "hedef.txt")
        self.assertEqual((self.klasor / "hedef.txt").read_bytes(), b"son")

    def test_bozuk_icerik(self):
        # Boyutu aynı tutarak yalnızca içeriği değiştiriyoruz.
        (self.klasor / "veri" / "ders" / "not.txt.v2").write_bytes(b"xxx")
        self.komut("indir", "ders", "not.txt", "hedef.txt", hata="İçerik değişmiş.")
        self.assertFalse((self.klasor / "hedef.txt").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
