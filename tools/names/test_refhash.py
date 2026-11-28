import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import refhash


class Hash64Test(unittest.TestCase):
    def test_published_vectors(self):
        vectors = {
            "hello": 0xCBD8A7B341BD9B02,
            "alpha/beta/gamma": 0x7489FBD94F2A4C86,
            "Sub/Dir/Item.Name": 0x3FC602FCF22D7472,
        }
        for text, expected in vectors.items():
            self.assertEqual(refhash.hash64(text), expected, text)

    def test_the_three_reference_paths(self):
        # Stored 64-bit column of the three type-255 rows in names.md.
        vectors = {
            "include/ps5_corebvh_rpfs.meta": 0x231CEFBB8BB125F3,
            "include/ps5_bvh8_rpfs.meta": 0x2AC17F072845103D,
            "include/xbsx_corebvh_rpfs.meta": 0x9CB28E0CD2475E75,
        }
        for text, expected in vectors.items():
            self.assertEqual(refhash.hash64(text), expected, text)

    def test_folding(self):
        self.assertEqual(refhash.hash64("ALPHA\\BETA\\GAMMA"), refhash.hash64("alpha/beta/gamma"))

    def test_bytes_input_is_folded_too(self):
        self.assertEqual(refhash.hash64(b"HELLO"), refhash.hash64("hello"))

    def test_only_ascii_case_folds(self):
        self.assertNotEqual(refhash.hash64("caf\u00e9/item"), refhash.hash64("caf\u00c9/item"))


class JoaatTest(unittest.TestCase):
    def test_published_vectors(self):
        vectors = {
            "alpha/beta": 0x75438640,
            "setup2.xml": 0xB2431223,
            "content.xml": 0xC3C23BCD,
        }
        for text, expected in vectors.items():
            self.assertEqual(refhash.joaat(text), expected, text)

    def test_the_three_reference_paths(self):
        vectors = {
            "include/ps5_corebvh_rpfs.meta": 0x930DA6A9,
            "include/ps5_bvh8_rpfs.meta": 0x8007A12C,
            "include/xbsx_corebvh_rpfs.meta": 0x78D93A9A,
        }
        for text, expected in vectors.items():
            self.assertEqual(refhash.joaat(text), expected, text)

    def test_case_and_separator_fold(self):
        self.assertEqual(refhash.joaat("COMMON:/DATA/A.XML"), refhash.joaat("common:/data/a.xml"))

    def test_stops_at_nul(self):
        self.assertEqual(refhash.joaat("alpha/beta\x00tail"), refhash.joaat("alpha/beta"))

    def test_leading_quote_limits_the_hashed_text(self):
        self.assertEqual(refhash.joaat('"alpha/beta"tail'), refhash.joaat("alpha/beta"))
        self.assertEqual(refhash.joaat('"alpha/beta'), refhash.joaat("alpha/beta"))


class ExtensionTest(unittest.TestCase):
    def test_stem_removes_only_the_last_extension(self):
        self.assertEqual(refhash.stem("a/b.c.meta"), "a/b.c")
        self.assertIsNone(refhash.stem("a/b"))
        self.assertIsNone(refhash.stem(".meta"))

    def test_extension_changes_a_no_type_key(self):
        self.assertNotEqual(refhash.joaat("include/a.meta"), refhash.joaat("include/a.xml"))
        self.assertNotEqual(refhash.joaat("include/a.meta"), refhash.joaat("include/a"))

    def test_extension_does_not_change_a_stem_hash(self):
        self.assertEqual(
            refhash.hash64(refhash.stem("levels/a/b.rpf")), refhash.hash64("levels/a/b")
        )
        self.assertNotEqual(refhash.hash64("levels/a/b.rpf"), refhash.hash64("levels/a/b"))


if __name__ == "__main__":
    unittest.main()
