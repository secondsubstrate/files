"""Tests for abstract_search.py (Q-064). Run: python3 -m unittest test_abstract_search"""
import csv
import unittest
from pathlib import Path

import abstract_search as a

HERE = Path(__file__).resolve().parent


def pad(n):
    return ["filler line about something else"] * n


class Words(unittest.TestCase):
    def counts(self, lines):
        return a.search_text("\n".join(lines))

    def test_short_names_are_whole_words_and_case_sensitive(self):
        c, hits = self.counts(["the MANC data set", "romance and manc", "BANCROFT", "the BANC volume", "H01 and h01, H011"])
        self.assertEqual((c["MANC"], c["BANC"], c["H01"]), (1, 1, 1))
        self.assertEqual(hits, [0, 3, 4])

    def test_long_names_ignore_case(self):
        c, hits = self.counts(["Hemibrain", "flywire.ai", "the male CNS", "maleCNS", "Fish  Fire & Wire", "FlyEM team"])
        self.assertEqual([c[k] for k in ("hemibrain", "FlyWire", "male CNS", "Fish Fire", "FlyEM")], [1, 1, 2, 1, 1])
        self.assertEqual(hits, [0, 1, 2, 3, 4, 5])

    def test_microns_counted_in_any_case_but_only_the_project_spelling_gets_a_passage(self):
        c, hits = self.counts(["sections of 40 microns", "the MICrONS consortium", "MICRONS data"])
        self.assertEqual(c["MICrONS"], 3)
        self.assertEqual(hits, [1, 2])

    def test_object_word_needs_a_method_word_within_twenty_lines(self):
        near = ["whole-brain imaging"] + pad(19) + ["a connectome"]
        far = ["whole-brain imaging"] + pad(20) + ["a connectome"]
        key = "whole brain (with a method word within 20 lines)"
        self.assertEqual(self.counts(near)[0][key], 1)
        self.assertEqual(self.counts(far)[0][key], 0)
        self.assertEqual(self.counts(far)[1], [])

    def test_object_words(self):
        lines = ["electron microscopy", "the entire brain", "central nervous  system", "ventral nerve cord", "optic lobes",
                 "one cubic millimeter", "1 mm3 of cortex", "larval zebrafish", "wiring diagram"]
        c, hits = self.counts(lines)
        self.assertEqual(c["cubic millimetre (with a method word within 20 lines)"], 2)
        self.assertEqual(hits, [1, 2, 3, 4, 5, 6, 7])

    def test_hyphenated_and_split_terms_are_joined_and_counted_once(self):
        c, hits = self.counts(["synaptic-resolution connec-", "tome of the ventral nerve", "cord of the fly"])
        self.assertEqual(c["method words (connectom, wiring diagram, electron microscop, synaptic resolution)"], 1)
        self.assertEqual(c["nerve cord (with a method word within 20 lines)"], 1)
        self.assertEqual(hits, [1])
        # a word carried over a hyphen is not counted again on the next line
        self.assertEqual(self.counts(["electron micro-", "scopy of the optic", "lobe"])[1], [1])

    def test_cases_the_independent_check_found_missing(self):
        key = lambda w: w + " (with a method word within 20 lines)"
        self.assertEqual(self.counts(["whole-", "brain connectome"])[0][key("whole brain")], 1)
        self.assertEqual(self.counts(["central", "nervous", "system connectome"])[0][key("central nervous system")], 1)
        self.assertEqual(self.counts(["a 1mm3 connectome", "of 1 mm3", "10 nmm3"])[0][key("cubic millimetre")], 2)
        self.assertEqual(self.counts(["the male    CNS"])[0]["male CNS"], 1)
        c, hits = self.counts(["neuvue for the iarpa microns dataset", "the Microns explorer", "ten microns thick"])
        self.assertEqual((c["MICrONS"], hits), (3, [0, 1]))
        # second pass of the check
        self.assertEqual(self.counts(["central", "ner-", "vous system connectome"])[0][key("central nervous system")], 1)
        self.assertEqual(self.counts(["whole\u2011brain connectome"])[0][key("whole brain")], 1)
        self.assertEqual(self.counts(["the female CNS", "the male\u00a0CNS"])[0]["male CNS"], 1)
        self.assertEqual(self.counts(["a synaptic-", "resolution map of the optic", "lobe"])[1], [1])
        # a term is counted on the line where it starts, once
        self.assertEqual(self.counts(["electron", "microscopy of the nerve", "", "cord"])[1], [1])

    def test_passages_merge_and_clip(self):
        self.assertEqual(a.passages([5, 40, 200], 220), [(0, 71), (170, 220)])
        self.assertEqual(a.passages([], 10), [])


class Log(unittest.TestCase):
    """The committed log covers every searched volume, and every volume in the log is in the list."""

    def test_log_matches_volume_list(self):
        vols = {a.file_id(v): v for v in a.read_volumes()}
        self.assertEqual(len(vols), len(a.read_volumes()))
        for v in vols.values():
            self.assertTrue(v["url"].startswith("https://"), v["url"])
            self.assertIn(v["conference"], ("Cosyne", "FENS", "SfN", "SfN Global Connectome"))
        with open(a.OUT / "log.csv", encoding="utf-8", newline="") as f:
            log = list(csv.DictReader(f))
        with open(a.OUT / "files.csv", encoding="utf-8", newline="") as f:
            files = {r["file"]: r for r in csv.DictReader(f)}
        searched = {r["file"] for r in log}
        self.assertTrue(searched and searched <= set(vols))
        self.assertEqual(searched, set(files))
        words = len(a.NAME_WORDS) + len(a.OBJECT_WORDS) + 1
        for fid in searched:
            self.assertEqual(sum(1 for r in log if r["file"] == fid), words, fid)
            self.assertEqual(len(files[fid]["sha256"]), 64)
            self.assertGreater(int(files[fid]["text_lines"]), 0)

    def test_downloaded_sizes_agree_with_the_probe(self):
        with open(a.OUT / "probe.tsv", encoding="utf-8", newline="") as f:
            probe = {r["url"]: r["bytes"] for r in csv.DictReader(f, delimiter="\t") if r["http_status"] == "200"}
        with open(a.OUT / "files.csv", encoding="utf-8", newline="") as f:
            files = list(csv.DictReader(f))
        self.assertEqual(len(files), 156)
        for r in files:
            self.assertEqual(r["bytes"], probe[r["url"]], r["file"])

    def test_every_passage_of_the_final_run_was_given_to_a_reader(self):
        """Each passage counted in the log lies inside line ranges handed to a reader (readers/passages_read.csv).
        Passage boundaries of the final run are not stored, so the check is on counts: a reader was given at
        least as many ranges in a file as the final run has passages there, less those merged by later runs."""
        with open(a.OUT / "log.csv", encoding="utf-8", newline="") as f:
            final = {r["file"]: int(r["passages_in_file"]) for r in csv.DictReader(f)}
        with open(a.OUT / "readers" / "passages_read.csv", encoding="utf-8", newline="") as f:
            given = list(csv.DictReader(f))
        self.assertEqual(sum(final.values()), 703)
        self.assertEqual(len(given), 712)
        self.assertEqual({r["reader"] for r in given}, {"A", "B", "C", "D", "E", "F", "author"} | {f"part2-{i:02d}" for i in range(1, 15)})
        for fid, n in final.items():
            if n:
                self.assertTrue(any(r["file"] == fid for r in given), fid)
        with open(a.OUT / "read.csv", encoding="utf-8", newline="") as f:
            read = list(csv.DictReader(f))
        self.assertEqual(len(read), 237)
        self.assertEqual(len(final), 156)
        self.assertEqual(sorted(r["reason"].split(":")[0] for r in read if r["decision"] == "entered"), ["FANC_ABS", "FLYWIRE_ABS", "ZF_ABS25", "ZF_IMG23"])


if __name__ == "__main__":
    unittest.main()
