import unittest
from python.execution_sequence import evaluate_bullish_execution_sequence

BASE = dict(
    four_h_trend_bullish=True,
    four_h_price_in_discount=True,
    four_h_demand_poi_identified=True,
    price_tapped_four_h_demand=True,
    fifteen_m_price_in_discount=True,
    fifteen_m_choch_completed_at_four_h_demand=True,
    fifteen_m_demand_causing_choch_identified=True,
    one_m_choch_completed=True,
    one_m_flip_confirmed=True,
    weak_fifteen_m_high_identified=True,
    weak_fifteen_m_high_price=1.1050,
)

class ExecutionSequenceTests(unittest.TestCase):
    def test_complete_sequence_allows_execution_consideration(self):
        x = evaluate_bullish_execution_sequence(**BASE)
        self.assertTrue(x.can_execute)
        self.assertEqual(x.target_type, "weak_15M_high")
        self.assertEqual(x.target_price, 1.1050)

    def test_missing_4h_trend_blocks(self):
        args = dict(BASE, four_h_trend_bullish=False)
        x = evaluate_bullish_execution_sequence(**args)
        self.assertFalse(x.can_execute)
        self.assertIn("4H bullish trend", x.missing_steps)

    def test_missing_4h_demand_tap_blocks(self):
        args = dict(BASE, price_tapped_four_h_demand=False)
        self.assertFalse(evaluate_bullish_execution_sequence(**args).can_execute)

    def test_missing_15m_choch_blocks(self):
        args = dict(BASE, fifteen_m_choch_completed_at_four_h_demand=False)
        self.assertFalse(evaluate_bullish_execution_sequence(**args).can_execute)

    def test_missing_causative_15m_demand_blocks(self):
        args = dict(BASE, fifteen_m_demand_causing_choch_identified=False)
        self.assertFalse(evaluate_bullish_execution_sequence(**args).can_execute)

    def test_missing_1m_choch_blocks(self):
        args = dict(BASE, one_m_choch_completed=False)
        self.assertFalse(evaluate_bullish_execution_sequence(**args).can_execute)

    def test_missing_1m_flip_blocks(self):
        args = dict(BASE, one_m_flip_confirmed=False)
        self.assertFalse(evaluate_bullish_execution_sequence(**args).can_execute)

    def test_missing_weak_target_blocks(self):
        args = dict(BASE, weak_fifteen_m_high_identified=False)
        self.assertFalse(evaluate_bullish_execution_sequence(**args).can_execute)

    def test_missing_target_price_blocks(self):
        args = dict(BASE, weak_fifteen_m_high_price=None)
        x = evaluate_bullish_execution_sequence(**args)
        self.assertFalse(x.can_execute)
        self.assertEqual(x.status, "NO TRADE — TARGET PRICE NOT PROVIDED")

    def test_killzone_is_context_not_mandatory_gate(self):
        args = dict(BASE, london_or_new_york_killzone_confirmed=False)
        self.assertTrue(evaluate_bullish_execution_sequence(**args).can_execute)

if __name__ == "__main__":
    unittest.main()
