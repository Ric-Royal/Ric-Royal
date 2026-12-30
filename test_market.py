import unittest

import market as m


class MarketTests(unittest.TestCase):
    def setUp(self):
        self.feed, _ = m.generate()
        self.cutoff = m.START + 100 * m.DAY

    def test_net_includes_fixed_and_variable_costs(self):
        self.assertAlmostEqual(m.ROUTES[0].net(50, 500), 23625)
        self.assertLess(m.ROUTES[1].net(52, 500), m.ROUTES[0].net(50, 500))

    def test_future_changes_cannot_change_a_decision(self):
        cutoff = self.cutoff
        truncated = {n: {d: p for d, p in s.items() if d <= cutoff}
                     for n, s in self.feed.items()}
        row = m.decide(self.feed, cutoff, 3, 500)
        self.assertNotIn("hold", row)
        self.assertEqual(row, m.decide(truncated, cutoff, 3, 500))

    def test_calendar_pairs_ignore_gaps_without_shifting_rows(self):
        series = {m.START + i * m.DAY: 20 + i for i in (0, 4, 6, 7, 10)}
        pairs = list(m.training_pairs(series, m.START + 7 * m.DAY, 3))
        self.assertEqual(pairs, [(-4, 3)])

    def test_changing_horizon_changes_label(self):
        series = {m.START + i * m.DAY: i + 1 for i in range(120)}
        self.assertEqual(m.predict(series, self.cutoff, 1), (101, 102))
        self.assertEqual(m.predict(series, self.cutoff, 5), (101, 106))

    def test_lack_of_fresh_quotes_blocks_both_options(self):
        del self.feed["near"][self.cutoff]
        self.assertEqual(m.decide(self.feed, self.cutoff, 3, 500)["hold"], "stale_quote")
        self.feed.pop("near")
        self.assertEqual(m.decide(self.feed, self.cutoff, 3, 500)["hold"], "missing_market")

    def test_invalid_inputs_and_missing_history(self):
        self.assertRaises(ValueError, m.decide, self.feed, self.cutoff, 3, -5)
        self.assertRaises(ValueError, m.predict, {}, self.cutoff, 7)
        series = {self.cutoff: float("nan")}
        self.assertEqual(m.predict(series, self.cutoff, 3), "invalid_quote")
        series[self.cutoff] = 42
        self.assertEqual(m.predict(series, self.cutoff, 3), "missing_weekly_anchor")
        series[self.cutoff - 4 * m.DAY] = 44
        self.assertEqual(m.predict(series, self.cutoff, 3), "short_history")

    def test_hold_accounting_and_realised_regret(self):
        report = m.backtest(details=True)
        self.assertEqual(report["scored"] + sum(report["holds"].values()), report["cutoffs"])
        self.assertEqual(report["scored"], 153)
        for row in report["decisions"]:
            if "hold" in row:
                self.assertNotIn("actual_net_kes", row)
                continue
            truth = row["actual_net_kes"]
            for method in report["methods"]:
                result = row[method]
                loss = max(truth.values()) - truth[result["market"]]
                self.assertAlmostEqual(result["regret_kes"], loss, places=2)


if __name__ == "__main__":
    unittest.main()
