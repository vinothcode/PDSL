import unittest
import pandas as pd
from python.stage10_replay_engine import to_ist_series, synchronized_snapshot, simulate_execution_ledger, performance_report

class Stage10ReplayEngineTests(unittest.TestCase):
    def test_naive_timestamp_is_ist(self):
        self.assertEqual(str(to_ist_series(["2026-01-01 09:15"]).iloc[0]), "2026-01-01 09:15:00")
    def test_utc_timestamp_converts_to_ist(self):
        self.assertEqual(str(to_ist_series(["2026-01-01T03:45:00Z"]).iloc[0]), "2026-01-01 09:15:00")
    def test_shared_cursor_filters_all_timeframes(self):
        candles={"1M":pd.DataFrame({"timestamp":["2026-01-01 09:15","2026-01-01 09:17"],"open":[1,2],"high":[1,2],"low":[1,2],"close":[1,2]})}
        ann=pd.DataFrame({"timestamp":["2026-01-01 09:15","2026-01-01 09:18"]})
        snap, events=synchronized_snapshot(candles,ann,"2026-01-01 09:17")
        self.assertEqual(len(snap["1M"]),2); self.assertEqual(len(events),1)
    def test_explicit_fills_and_fees(self):
        data=pd.DataFrame([["T","2026-01-01 09:15","ENTRY","buy",100,2,1],["T","2026-01-01 10:00","EXIT","buy",105,2,1]],
            columns=["trade_id","timestamp","event_type","direction","price","quantity","fees"])
        result=simulate_execution_ledger(data)
        self.assertAlmostEqual(result.iloc[0].net_pnl,8.0)
        self.assertEqual(performance_report(result)["trades"],1)
    def test_partial_exit(self):
        data=pd.DataFrame([["T","2026-01-01 09:15","ENTRY","sell",100,2,0],["T","2026-01-01 09:30","EXIT","sell",95,1,0]],
            columns=["trade_id","timestamp","event_type","direction","price","quantity","fees"])
        result=simulate_execution_ledger(data)
        self.assertEqual(result.iloc[0].status,"PARTIALLY_CLOSED")
        self.assertEqual(result.iloc[0].net_pnl,5.0)

if __name__ == "__main__": unittest.main()
