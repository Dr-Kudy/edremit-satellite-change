"""Tests exercise the local release, with no GIS dependencies or network calls."""
import csv
import gzip
import json
from collections import Counter
import math
from pathlib import Path
import tempfile
import unittest
from urllib.parse import urlsplit

from edremit.analysis import (
    ROOT, DATA, TRACKS, YEARS, analyse, cells, centre, components,
    decisions, omit_count, passes, rows, scenes, screen, site_series, verify, write,
)


class Rules(unittest.TestCase):
    def test_inclusive_cutoffs(self):
        self.assertTrue(passes(-.15, .10))
        self.assertFalse(passes(-.14999, .10))
        self.assertFalse(passes(-.15, .09999))
        self.assertEqual(decisions([0]*5, [0, 1, 3, 4, 6]), (3, 4))
        with self.assertRaises(ValueError):
            decisions([0]*5, [3]*4)

    def test_both_tracks_and_all_optical_pairs_required(self):
        obs = (-.15, .1)*3 + (3, 4, 3, 4)
        self.assertEqual(screen({(5, 4): obs})[0], {(5, 4)})
        for i, low in enumerate((0, 0, 0, 0, 0, 0, 2.999, 3, 2.999, 3)):
            self.assertFalse(screen({(5, 4): obs[:i]+(low,)+obs[i+1:]})[0])

    def test_row_col_and_diagonal(self):
        self.assertEqual(centre((106, 164)), (495270, 4381430))
        self.assertEqual(centre((0, 0)), (485430, 4387790))
        self.assertEqual(components({(0, 0), (1, 1), (2, 1)}), [[(0, 0)], [(1, 1), (2, 1)]])

    def test_median_after_date_deletion(self):
        seq = {(track, y): [value]*5 for track in TRACKS for y, value in [(2018, 0), (2026, 3)]}
        self.assertEqual(omit_count(seq), 25)
        seq[131, 2026] = [2]*5
        self.assertEqual(omit_count(seq), 0)

    def test_malformed_rows_are_rejected(self):
        with gzip.open(DATA/"cells.csv.gz", "rt") as stream:
            header, example = next(stream), next(stream)
        with tempfile.TemporaryDirectory() as tmp:
            for bad in (example+example, example.replace(",", ",nan,", 1)):
                with gzip.open(Path(tmp)/"cells.csv.gz", "wt") as out:
                    out.write(header+bad)
                with self.assertRaises(ValueError):
                    list(cells(Path(tmp)))


class Snapshot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        verify()
        cls.report, cls.tables = analyse()

    def test_source_ledger(self):
        items = scenes()
        self.assertEqual(len(set(x["id"] for x in items)), 97)
        self.assertEqual(Counter(i["role"] for i in items), {"optical": 14, "display": 6, "radar": 77})
        count = Counter((i.get("track"), i["datetime"][:4]) for i in items if i["role"] == "radar")
        self.assertEqual([count[t, str(y)] for t in TRACKS for y in (2018, 2026)], [5]*4)
        assets = [url for i in items for d in (i, i.get("same_product_c1", {}))
                  for url in d.get("assets", {}).values()]
        self.assertEqual(len(set(assets)), 195)
        for url in assets:
            u = urlsplit(url)
            self.assertEqual(u.scheme, "https")
            self.assertFalse(u.query or u.username or u.password)

    def test_frame_and_season(self):
        s = self.report
        self.assertEqual([s[x] for x in ("common", "both_august", "also_spring", "spring_reversal",
                                         "radar_both", "selected")], [45524, 1387, 449, 135, 291, 7])
        self.assertEqual(s["group_sizes"], [1, 1, 1, 3, 1])
        self.assertAlmostEqual(s["landsat_ndvi"]["spring"]["mean"], .0224, places=4)
        self.assertAlmostEqual(s["landsat_ndvi"]["aug"]["mean"], -.0223, places=4)
        for season in ("spring", "aug"):
            values = s["landsat_ndvi"][season]
            self.assertAlmostEqual(values["mean"], (values["early"]+values["late"])/2, places=5)

    def test_radiometry_tail(self):
        r = self.report["radiometry"]
        self.assertEqual((r["checked"], r["dn_mismatch"], r["land_mismatch"]), (26542006, 118336, 1053))
        self.assertEqual((r["strict_support"], r["strict_both"], r["strict_repeat"]), (45465, 1383, 449))
        self.assertEqual(r["different_candidates"], 0)
        self.assertEqual(len(rows("radiometry.csv")), 18)
        self.assertTrue(all(float(x["p95_abs"]) < .003 for x in rows("radiometry.csv")))

    def test_sensitivity_and_membership(self):
        self.assertEqual([r["count"] for r in self.tables["sensitivity.csv"]], [54,26,14,14,7,5,5,3,3])
        self.assertEqual(self.report["extra_years"], ["01","02","03","04b"])
        self.assertEqual(self.report["priority"], ["02","03","04b"])
        self.assertEqual([s["omit_25"] for s in self.tables["sites.csv"]], [25]*6+[6,0,0])

    def test_power_and_spatial_support(self):
        obs, shifted = site_series(DATA)
        self.assertEqual(len(rows("offsets.csv")), 9*9*20)
        self.assertEqual(len(rows("power.csv")), 9*77)
        self.assertEqual(len(obs), 9)
        for name in obs:
            for t in TRACKS:
                for y in YEARS:
                    self.assertIn(len(obs[name][t,y]), range(2, 7))
                for y in [2018, 2026]:
                    for a, b in zip(obs[name][t,y], shifted[name][t,y,(0,0)], strict=True):
                        self.assertAlmostEqual(a, b, places=6)
        # Median of five logs agrees with log of the median of five positive powers.
        from statistics import median
        for t, expected in [(36,5.15766), (131,6.67661)]:
            power = [median(10**(v/10) for v in obs["04b"][t, y]) for y in (2018,2026)]
            self.assertAlmostEqual(10*math.log10(power[1]/power[0]), expected, places=5)
        self.assertTrue(all(x["vs_2018_db"] >= 3 for x in self.tables["annual.csv"]
                            if x["site"] == "04b" and x["year"] >= 2022))

    def test_export_matches_frozen_results(self):
        with tempfile.TemporaryDirectory() as tmp:
            write(Path(tmp), self.report, self.tables)
            for key in ("summary.json", *self.tables):
                self.assertEqual((Path(tmp)/key).read_bytes(), (ROOT/"results"/key).read_bytes())
