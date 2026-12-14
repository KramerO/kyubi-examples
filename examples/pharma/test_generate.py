"""Tests für den Pharma-Stammdaten-Erzeuger (WP-37.1). Nur Standardbibliothek.

Aufruf:  python3 -m unittest examples/pharma/test_generate.py
"""

from __future__ import annotations

import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate  # noqa: E402


def _read(folder: Path, name: str) -> list[dict[str, str]]:
    with (folder / f"{name}.csv").open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


class GenerateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        cls.folder = Path(cls._tmp.name) / "a"
        cls.counts = generate.generate(cls.folder, seed=37)

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def test_same_seed_gives_identical_files(self) -> None:
        other = Path(self._tmp.name) / "b"
        generate.generate(other, seed=37)
        for name in self.counts:
            self.assertEqual((self.folder / f"{name}.csv").read_bytes(),
                             (other / f"{name}.csv").read_bytes(), name)

    def test_different_seed_changes_output(self) -> None:
        other = Path(self._tmp.name) / "c"
        generate.generate(other, seed=38)
        self.assertNotEqual((self.folder / "wirkstoffe.csv").read_bytes(),
                            (other / "wirkstoffe.csv").read_bytes())

    def test_counts(self) -> None:
        self.assertEqual(self.counts["laender"], len(generate.LAENDER))
        self.assertEqual(self.counts["wirkstoffe"], 200)
        self.assertEqual(self.counts["produkte"], 800)
        self.assertEqual(self.counts["packungen"], 2000)
        self.assertEqual(self.counts["hersteller"], 150 + round(150 * generate.DUPLICATE_RATE))

    def test_regions_are_the_ones_used_by_countries(self) -> None:
        used = {region for _, _, region in generate.LAENDER}
        self.assertEqual({r["region"] for r in _read(self.folder, "regionen")}, used)

    def test_wirkstoff_names_are_unique(self) -> None:
        names = [r["name"] for r in _read(self.folder, "wirkstoffe")]
        self.assertEqual(len(names), len(set(names)))

    def test_references_resolve(self) -> None:
        wirk = {r["wirkstoff_id"] for r in _read(self.folder, "wirkstoffe")}
        herst = {r["hersteller_id"] for r in _read(self.folder, "hersteller")}
        prods = _read(self.folder, "produkte")
        self.assertTrue(all(p["wirkstoff_id"] in wirk for p in prods))
        self.assertTrue(all(p["hersteller_id"] in herst for p in prods))
        prod_ids = {p["produkt_id"] for p in prods}
        self.assertTrue(all(p["produkt_id"] in prod_ids for p in _read(self.folder, "packungen")))

    def test_duplicates_are_case_variants_of_existing_names(self) -> None:
        rows = _read(self.folder, "hersteller")
        originals = rows[:150]
        dups = rows[150:]
        self.assertEqual(len(dups), round(150 * generate.DUPLICATE_RATE))
        original_names = {r["name"] for r in originals}
        for dup in dups:
            self.assertIn(dup["name"], {n.upper() for n in original_names})

    def test_countries_have_iso_codes(self) -> None:
        codes = [r["land_code"] for r in _read(self.folder, "laender")]
        self.assertTrue(all(len(c) == 2 and c.isupper() for c in codes))
        self.assertEqual(len(codes), len(set(codes)))


if __name__ == "__main__":
    unittest.main()
