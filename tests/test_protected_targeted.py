import unittest
from python.protected_targeted import classify_low, classify_high, evaluate_protected_swing_break, profit_target_note

class ProtectedTargetedTests(unittest.TestCase):
    def test_low_protected(self):
        self.assertEqual(classify_low(price=100,made_new_high=True).status,"protected")
    def test_low_targeted(self):
        x=classify_low(price=100,made_new_high=False,preceding_highs_consistently_advanced=True,latest_high_failed_to_advance=True)
        self.assertEqual(x.status,"targeted")
    def test_high_protected(self):
        self.assertEqual(classify_high(price=120,made_new_low=True).status,"protected")
    def test_high_targeted(self):
        x=classify_high(price=120,made_new_low=False,preceding_lows_consistently_declined=True,latest_low_failed_to_decline=True)
        self.assertEqual(x.status,"targeted")
    def test_unclassified(self):
        self.assertEqual(classify_low(price=100,made_new_high=False).status,"unclassified")
    def test_m15_wick_not_break(self):
        x=classify_low(price=100,made_new_high=True)
        b=evaluate_protected_swing_break(swing=x,timeframe="M15",candle_open=101,candle_high=102,candle_low=99,candle_close=101)
        self.assertFalse(b.broken); self.assertEqual(b.method,"body_close")
    def test_h4_body_break(self):
        x=classify_low(price=100,made_new_high=True)
        b=evaluate_protected_swing_break(swing=x,timeframe="H4",candle_open=101,candle_high=102,candle_low=99,candle_close=99)
        self.assertTrue(b.broken)
    def test_m1_wick_break(self):
        x=classify_low(price=100,made_new_high=True)
        b=evaluate_protected_swing_break(swing=x,timeframe="M1",candle_open=101,candle_high=102,candle_low=99,candle_close=101)
        self.assertTrue(b.broken); self.assertEqual(b.method,"wick")
    def test_m5_unspecified(self):
        x=classify_high(price=120,made_new_low=True)
        b=evaluate_protected_swing_break(swing=x,timeframe="M5",candle_open=119,candle_high=121,candle_low=118,candle_close=119)
        self.assertIsNone(b.method); self.assertIn("UNSPECIFIED",b.explanation)
    def test_targeted_profit_note(self):
        x=classify_low(price=100,made_new_high=False,preceding_highs_consistently_advanced=True,latest_high_failed_to_advance=True)
        self.assertIn("profit-taking",profit_target_note(x))

if __name__ == "__main__": unittest.main()
