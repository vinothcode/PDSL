import unittest
from python.market_structure import (
    Candle, StructureContext, detect_structure_break,
    resolve_expectational_orderflow, apply_htf_break_to_trend,
    trend_confirmation_from_marked_swings,
)

class TestBookStructureRules(unittest.TestCase):
    def test_htf_wick_only_does_not_break(self):
        r = detect_structure_break(Candle(10, 12, 9, 10.5), 11, "bullish", "H4")
        self.assertFalse(r.broken)
        self.assertEqual(r.method, "body_close")

    def test_htf_body_close_breaks(self):
        r = detect_structure_break(Candle(10, 12, 9, 11.5), 11, "bullish", "M15")
        self.assertTrue(r.broken)

    def test_m1_wick_break_counts(self):
        r = detect_structure_break(Candle(10, 11.2, 9, 10.2), 11, "bullish", "M1")
        self.assertTrue(r.broken)
        self.assertEqual(r.method, "wick")

    def test_daily_overrides_h4(self):
        d = StructureContext("D1", "bullish")
        h = StructureContext("H4", "bearish")
        self.assertEqual(resolve_expectational_orderflow([h, d]).timeframe, "D1")

    def test_confirmed_trend_persists_without_body_close_break(self):
        c = Candle(10, 12, 9, 10.5)
        self.assertEqual(apply_htf_break_to_trend("bullish", c, 9.5, "H4"), "bullish")

    def test_two_highs_or_lows_must_be_explicitly_marked(self):
        self.assertIsNone(trend_confirmation_from_marked_swings())
        self.assertEqual(trend_confirmation_from_marked_swings(two_highs_confirmed=True), "bullish")
        self.assertEqual(trend_confirmation_from_marked_swings(two_lows_confirmed=True), "bearish")

if __name__ == "__main__":
    unittest.main()
