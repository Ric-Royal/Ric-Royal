import unittest
from dataclasses import replace
from datetime import date
from decimal import Decimal

from civic import NOTICES, retrieve
from verify import A, B, C, check


class VersionTests(unittest.TestCase):
    query = "When does the produce market close?"

    def test_delayed_amendment(self):
        self.assertEqual(retrieve(self.query, date(2024, 4, 14))["source"], "A/1")
        result = retrieve(self.query, date(2024, 4, 15))
        self.assertEqual(result["source"], "A/2")
        self.assertEqual(result["quote"], NOTICES[1].text)

    def test_draft_is_never_effective(self):
        self.assertEqual(retrieve(self.query, date(2024, 6, 1))["source"], "A/2")

    def test_ambiguous_amendment(self):
        other = replace(NOTICES[1], reference="A/4", text="Closed for repair.")
        self.assertIn("hold", retrieve(self.query, date(2024, 5, 2), NOTICES + (other,)))

    def test_unpublished_and_unrelated(self):
        self.assertIn("hold", retrieve(self.query, date(2024, 1, 1)))
        self.assertIn("hold", retrieve("market taxes", date(2024, 6, 1)))
        late = replace(NOTICES[1], published=date(2025, 1, 1))
        self.assertIn("hold", retrieve(self.query, date(2024, 7, 1), [late]))


class PriceTests(unittest.TestCase):
    def test_wrong_market_or_unit(self):
        for q in [C, replace(B, unit="KES/bag"), replace(B, item="rice")]:
            self.assertEqual(check(A, q, "20")["status"], "hold")

    def test_recomputed_percentage(self):
        self.assertEqual(check(A, B, "20.00")["status"], "match")
        self.assertEqual(check(A, B, "10")["computed_pct"], "20")
        self.assertEqual(check(A, B, "10")["status"], "review")

    def test_invalid_base(self):
        self.assertEqual(check(B, A, "0")["status"], "hold")
        for price in ["NaN", "0", "-5", "Infinity"]:
            self.assertEqual(check(replace(A, price=Decimal(price)), B, "2")["status"], "hold")

    def test_rounding_preserves_direction(self):
        slightly_lower = replace(B, price=Decimal("39.9999"))
        self.assertEqual(check(A, slightly_lower, "0.00")["status"], "review")
        self.assertEqual(check(A, slightly_lower, "-0.00")["status"], "match")
        self.assertEqual(check(A, replace(B, price=Decimal("40.02")), "0.1")["status"], "match")


if __name__ == "__main__":
    unittest.main()
