"""Tests for count.py (run: python3 -m unittest test_q087 from this folder)."""
import csv
import tempfile
import unittest
from pathlib import Path

import count

BASE = {"id": "a", "status": "include", "first_author": "X", "year": "2000", "doi": "10/x", "organism": "mouse",
        "mammal": "yes", "region_class": "neocortex", "preparation": "slice", "connection_type": "PC-PC",
        "n_connections": "2", "n_synapses": "3", "n_bound": "exact", "size_measure": "PSD area",
        "strength_measure": "EPSP", "level": "connection", "relation": "r=0.7", "open_data": "yes", "note": "",
        "size_kind": "dimension", "strength_kind": "transmission"}


def write(rows):
    f = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, newline="")
    w = csv.DictWriter(f, fieldnames=list(BASE), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    f.close()
    return Path(f.name)


class CountTests(unittest.TestCase):
    def rows(self):
        return [dict(BASE),
                dict(BASE, id="b", region_class="hippocampus", preparation="culture", n_synapses="10",
                     level="synapse", open_data="no"),
                dict(BASE, id="c", mammal="no", organism="fly", region_class="other", preparation="invertebrate",
                     n_synapses="", n_bound="unknown", n_connections="5"),
                dict(BASE, id="d", status="disputed", n_synapses="7", n_bound="lower")]

    def test_main_counts(self):
        s = count.summarise(count.load(write(self.rows())))
        self.assertEqual(s["main"]["all"]["works"], 3)
        self.assertEqual(s["main"]["all"]["synapses"], 13)
        self.assertEqual(s["main"]["all"]["works_without_synapse_count"], 1)
        self.assertEqual(s["main"]["mammalian_cortex"]["synapses"], 13)
        self.assertEqual(s["main"]["mammalian_cortex_not_culture"]["synapses"], 3)
        self.assertEqual(s["main"]["mammalian_cortex_culture"]["synapses"], 10)
        self.assertEqual(s["main"]["synapse_level"]["ids"], ["b"])
        self.assertEqual(s["main"]["open_paired_values"]["works"], 2)

    def test_disputed_only_in_second_count(self):
        s = count.summarise(count.load(write(self.rows())))
        self.assertEqual(s["with_disputed"]["all"]["synapses"], 20)
        self.assertTrue(s["with_disputed"]["all"]["any_lower_bound"])
        self.assertFalse(s["main"]["neocortex"]["any_lower_bound"])
        self.assertIn("≥", count.to_markdown(s, 0))

    def test_approx_and_size_kind(self):
        rows = [dict(BASE), dict(BASE, id="e", n_bound="approx", n_synapses="17", size_kind="count")]
        s = count.summarise(count.load(write(rows)))
        self.assertEqual(s["main"]["size_dimension"]["synapses"], 3)
        self.assertEqual(s["main"]["size_count"]["synapses"], 17)
        self.assertEqual(s["main"]["cortex_not_culture_size_dimension"]["ids"], ["a"])
        self.assertEqual(s["main"]["acute_tissue_size_transmission"]["ids"], ["a"])
        self.assertIn("≈20", count.to_markdown(s, 0))
        with self.assertRaises(ValueError):
            count.load(write([dict(BASE, size_kind="weight")]))

    def test_rejects_bad_values(self):
        for bad in (dict(BASE, status="maybe"), dict(BASE, preparation="dish"),
                    dict(BASE, n_bound="unknown"), dict(BASE, n_synapses="many")):
            with self.assertRaises(ValueError):
                count.load(write([bad]))
        with self.assertRaises(ValueError):
            count.load(write([dict(BASE), dict(BASE)]))
        p = write([dict(BASE)])
        p.write_text(p.read_text().rstrip("\n") + ",extra\n")
        with self.assertRaises(ValueError):
            count.load(p)


if __name__ == "__main__":
    unittest.main()
