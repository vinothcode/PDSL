import unittest
import pandas as pd
from python.historical_chart_replay import load_candles, load_annotations, build_replay_figure, available_trade_ids

CANDLES = pd.DataFrame([
    {"timestamp":"2026-01-01 09:00","open":100,"high":103,"low":99,"close":102},
    {"timestamp":"2026-01-01 09:15","open":102,"high":104,"low":101,"close":103},
])
ANNOTATIONS = pd.DataFrame([
    {"trade_id":"T1","timeframe":"4H","timestamp":"2026-01-01 09:00","annotation_type":"demand_zone",
     "price":None,"zone_low":98,"zone_high":100,"zone_start":"2026-01-01 09:00","zone_end":"2026-01-01 10:00",
     "direction":"buy","label":"4H Demand","notes":"Manually marked"},
    {"trade_id":"T1","timeframe":"15M","timestamp":"2026-01-01 09:15","annotation_type":"choch",
     "price":103,"zone_low":None,"zone_high":None,"zone_start":None,"zone_end":None,
     "direction":"buy","label":"15M CHoCH","notes":"Manually marked"},
])

class ReplayTests(unittest.TestCase):
    def test_load_candles(self):
        x=load_candles(CANDLES)
        self.assertEqual(len(x),2)

    def test_invalid_candle_rejected(self):
        bad=CANDLES.copy(); bad.loc[0,"high"]=98
        with self.assertRaises(ValueError): load_candles(bad)

    def test_load_annotations(self):
        x=load_annotations(ANNOTATIONS)
        self.assertEqual(x.iloc[0]["timeframe"],"4H")

    def test_build_4h_chart_with_zone(self):
        c=load_candles(CANDLES); a=load_annotations(ANNOTATIONS)
        fig=build_replay_figure(c,a,"4H","T1")
        self.assertEqual(len(fig.data),1)
        self.assertEqual(len(fig.layout.shapes),1)

    def test_build_15m_chart_with_choch_marker(self):
        c=load_candles(CANDLES); a=load_annotations(ANNOTATIONS)
        fig=build_replay_figure(c,a,"15M","T1")
        self.assertEqual(len(fig.data),2)

    def test_trade_ids(self):
        self.assertEqual(available_trade_ids(ANNOTATIONS),["T1"])

if __name__=="__main__": unittest.main()
