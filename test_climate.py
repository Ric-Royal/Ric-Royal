import unittest
from dataclasses import replace
from datetime import date

from climate import Observation, example, screen


class ScreenTests(unittest.TestCase):
    def setUp(self):
        self.rows = example()
        self.cutoff = date(2025, 4, 10)

    def report(self):
        return screen(self.rows, self.cutoff)

    def test_both_signals_trigger_review(self):
        result = self.report()
        self.assertEqual(result["status"], "field_review")
        self.assertEqual(result["rainfall_change_pct"], -50)
        self.assertEqual(result["ndvi_change"], -0.14)

    def test_zero_is_a_reading_but_missing_or_invalid_is_not(self):
        self.assertEqual(self.rows[-1].rain_mm, 0)
        self.assertEqual(self.report()["valid_rain_days"], 10)
        for value in (None, -1, float("nan"), float("inf")):
            with self.subTest(value=value):
                self.rows[-1] = replace(self.rows[-1], rain_mm=value)
                self.assertEqual(self.report()["status"], "withhold")
                self.assertNotIn("rainfall_change_pct", self.report())

    def test_late_publication_and_future_observation(self):
        tomorrow = date(2025, 4, 11)
        self.rows[-1] = replace(self.rows[-1], available=tomorrow)
        self.rows.append(Observation(tomorrow, tomorrow, 75))
        self.assertEqual(self.report()["valid_rain_days"], 9)
        self.assertEqual(self.report()["status"], "withhold")

    def test_other_month_does_not_fill_the_gap(self):
        self.rows.pop()
        march = date(2025, 3, 10)
        self.rows.append(Observation(march, march, 3))
        self.assertEqual(self.report()["status"], "withhold")

    def test_match_only_clear_image_dates_across_years(self):
        self.rows = [
            replace(r, ndvi=0.97 if r.day.year < 2025 else 0.01,
                    clear_sky=r.day.year < 2025) if r.day.day == 3 else r
            for r in self.rows
        ]
        self.assertEqual(self.report()["valid_image_days"], [6, 9])
        self.assertEqual(self.report()["baseline_ndvi"], .62)
        self.rows[-2] = replace(self.rows[-2], ndvi=1.5)
        self.assertEqual(self.report()["status"], "withhold")

    def test_historical_quality_can_shrink_the_reference(self):
        self.rows[1] = replace(self.rows[1], gauge_ok=False)
        self.assertEqual(self.report()["reference_years"], [2021, 2022, 2023, 2024])
        self.rows[12] = replace(self.rows[12], clear_sky=False)
        self.assertEqual(self.report()["status"], "withhold")

    def test_zero_baseline(self):
        self.rows = [replace(row, rain_mm=0) for row in self.rows]
        self.assertEqual(self.report()["status"], "withhold")

    def test_single_signal_and_no_signals(self):
        self.rows = [replace(row, ndvi=.62) for row in self.rows]
        self.assertEqual(self.report()["status"], "check_disagreement")
        self.rows = [replace(row, rain_mm=4) for row in self.rows]
        self.assertEqual(self.report()["status"], "monitor")

    def test_duplicate_dates_raise(self):
        self.rows.append(self.rows[0])
        with self.assertRaises(ValueError):
            self.report()
