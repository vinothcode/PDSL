import tempfile
import unittest
from pathlib import Path
from python.historical_chart_analyzer import analyze_annotated_trade, summarize_results, analyze_csv

BASE = {
    "trade_id":"T001", "date":"2026-01-05", "instrument":"EURUSD", "direction":"buy",
    "daily_context_reviewed":"true", "four_h_structure_reviewed":"true",
    "fifteen_m_structure_reviewed":"true", "liquidity_inducement_reviewed":"true",
    "protected_targeted_reviewed":"true", "choch_flip_reviewed":"true",
    "four_h_trend_bullish":"true", "four_h_price_in_discount":"true",
    "four_h_demand_poi_identified":"true", "price_tapped_four_h_demand":"true",
    "fifteen_m_price_in_discount":"true", "fifteen_m_choch_completed_at_four_h_demand":"true",
    "fifteen_m_demand_causing_choch_identified":"true", "one_m_choch_completed":"true",
    "one_m_flip_confirmed":"true", "weak_fifteen_m_high_identified":"true",
    "weak_fifteen_m_high_price":"1.1050", "stop_loss_pips":"2.0", "achieved_r":"4.0",
    "first_opposing_1m_zone_broken":"false", "sequence_complete":"true",
}

class HistoricalAnalyzerTests(unittest.TestCase):
    def test_complete_bullish_sequence(self):
        r=analyze_annotated_trade(BASE)
        self.assertTrue(r["sequence_status"].startswith("SEQUENCE COMPLETE"))
        self.assertEqual(r["target_price"],1.105)

    def test_missing_sequence_item_no_trade(self):
        row=dict(BASE,one_m_flip_confirmed="false")
        r=analyze_annotated_trade(row)
        self.assertEqual(r["decision"],"NO TRADE")
        self.assertIn("1M flip",r["missing_sequence_steps"])

    def test_review_register_is_audit_not_silent_rule(self):
        row=dict(BASE,liquidity_inducement_reviewed="false")
        r=analyze_annotated_trade(row)
        self.assertEqual(r["decision"],"SEQUENCE COMPLETE — REVIEW MANAGEMENT")
        self.assertIn("liquidity_inducement_reviewed",r["review_items_missing"])

    def test_bearish_mirror_not_invented(self):
        row=dict(BASE,direction="sell")
        r=analyze_annotated_trade(row)
        self.assertEqual(r["status"],"UNSPECIFIED — DO NOT GUESS")

    def test_exact_25_stop_unspecified_management(self):
        row=dict(BASE,stop_loss_pips="2.5")
        r=analyze_annotated_trade(row)
        self.assertEqual(r["management_status"],"UNSPECIFIED — DO NOT GUESS")

    def test_gold_management_not_generalized(self):
        row=dict(BASE,instrument="XAUUSD")
        r=analyze_annotated_trade(row)
        self.assertEqual(r["management_status"],"UNSPECIFIED — DO NOT GUESS")

    def test_incomplete_sequence_blocks_management(self):
        row=dict(BASE,sequence_complete="false",one_m_flip_confirmed="false")
        r=analyze_annotated_trade(row)
        self.assertEqual(r["management_status"],"NOT EVALUATED")

    def test_summary_counts(self):
        a=analyze_annotated_trade(BASE)
        b=analyze_annotated_trade(dict(BASE,one_m_flip_confirmed="false"))
        s=summarize_results([a,b])
        self.assertEqual(s["total"],2)
        self.assertEqual(s["sequence_complete"],1)
        self.assertEqual(s["no_trade"],1)

    def test_invalid_boolean_rejected_in_trade(self):
        row=dict(BASE,one_m_flip_confirmed="maybe")
        with self.assertRaises(ValueError):
            analyze_annotated_trade(row)

    def test_csv_loader_and_exportable_results(self):
        import csv
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"in.csv"
            with p.open("w",newline="",encoding="utf-8") as f:
                w=csv.DictWriter(f,fieldnames=list(BASE))
                w.writeheader(); w.writerow(BASE)
            r=analyze_csv(p)
            self.assertEqual(len(r),1)
            self.assertEqual(r[0]["decision"],"SEQUENCE COMPLETE — REVIEW MANAGEMENT")

if __name__=="__main__":
    unittest.main()
