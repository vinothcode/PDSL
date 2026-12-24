import unittest
from python.trade_management import management_rule_for_trade, apply_management_event, replay_annotated_backtest, spread_handling_instruction

class ManagementTests(unittest.TestCase):
    def test_eurusd_below_25_pips(self):
        x = management_rule_for_trade(instrument="EURUSD", stop_loss_pips=2.4)
        self.assertEqual(x.close_fraction_of_original, 0.20)
        self.assertFalse(x.move_stop_to_entry)

    def test_partial_at_4r(self):
        x = apply_management_event(instrument="EURUSD", stop_loss_pips=2.0, achieved_r=4.0)
        self.assertEqual(x.close_fraction_of_original, 0.20)

    def test_no_partial_before_4r(self):
        x = apply_management_event(instrument="EURUSD", stop_loss_pips=2.0, achieved_r=3.9)
        self.assertEqual(x.status, "WAIT")

    def test_eurusd_above_25_breakeven_on_opposing_zone_break(self):
        x = apply_management_event(instrument="EURUSD", stop_loss_pips=2.6, first_opposing_1m_zone_broken=True)
        self.assertTrue(x.move_stop_to_entry)

    def test_above_25_without_break_waits(self):
        x = apply_management_event(instrument="EURUSD", stop_loss_pips=3.0)
        self.assertEqual(x.status, "WAIT")

    def test_exactly_25_unspecified(self):
        x = management_rule_for_trade(instrument="EURUSD", stop_loss_pips=2.5)
        self.assertEqual(x.status, "UNSPECIFIED — DO NOT GUESS")

    def test_gold_not_generalized(self):
        x = management_rule_for_trade(instrument="XAUUSD", stop_loss_pips=2.0)
        self.assertEqual(x.status, "UNSPECIFIED — DO NOT GUESS")

    def test_news_requires_manual_choice(self):
        x = apply_management_event(instrument="EURUSD", stop_loss_pips=2.0, high_impact_news_approaching=True)
        self.assertEqual(x.status, "RISK_REDUCTION_REQUIRED")

    def test_sell_spread_instruction(self):
        self.assertIn("adding the spread", spread_handling_instruction(side="sell", spread_pips=1.0))

    def test_buy_spread_instruction_has_no_guessed_offset(self):
        self.assertIn("slightly", spread_handling_instruction(side="buy", spread_pips=1.0))

    def test_backtest_incomplete_sequence_no_trade(self):
        out = replay_annotated_backtest([{"instrument":"EURUSD","stop_loss_pips":2.0,"achieved_r":4.0,
            "first_opposing_1m_zone_broken":False,"sequence_complete":False}])
        self.assertEqual(out[0]["decision"], "NO TRADE")

    def test_backtest_valid_sequence_replays_management(self):
        out = replay_annotated_backtest([{"instrument":"EURUSD","stop_loss_pips":2.0,"achieved_r":4.0,
            "first_opposing_1m_zone_broken":False,"sequence_complete":True}])
        self.assertEqual(out[0]["close_fraction_of_original"], 0.20)

if __name__ == "__main__":
    unittest.main()
