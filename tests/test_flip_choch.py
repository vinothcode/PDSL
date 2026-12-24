import unittest
from python.flip_choch import assess_flip, assess_choch

class FlipChochTests(unittest.TestCase):
    def test_protrend_flip_after_poi_departure_is_continuation_context(self):
        x=assess_flip(flip_type="S2D",trend_relation="pro_trend",followed_departure_from_poi=True)
        self.assertTrue(x.usable_as_continuation_context)
        self.assertFalse(x.valid_as_standalone_entry)
    def test_flip_alone_not_entry(self):
        x=assess_flip(flip_type="D2S",trend_relation="pro_trend",followed_departure_from_poi=False)
        self.assertFalse(x.valid_as_standalone_entry)
        self.assertFalse(x.usable_as_continuation_context)
    def test_countertrend_flip_requires_choch(self):
        x=assess_flip(flip_type="S2D",trend_relation="counter_trend",followed_departure_from_poi=True)
        self.assertEqual(x.status,"CHoCH_AND_HTF_POI_REQUIRED")
    def test_flip_with_sweep_not_flip_only(self):
        x=assess_flip(flip_type="D2S",trend_relation="pro_trend",followed_departure_from_poi=True,liquidity_swept_as_part_of_flip=True)
        self.assertEqual(x.status,"NOT_A_FLIP_ONLY_EVENT")
    def test_choch_all_components(self):
        x=assess_choch(direction="bullish",liquidity_swept=True,opposite_direction_movement=True,htf_poi_present=True,htf_poi_timeframe="H4",trend_relation="counter_trend")
        self.assertTrue(x.valid_book_conditions)
        self.assertEqual(x.status,"COUNTERTREND_CHoCH_WITH_HTF_POI")
    def test_choch_requires_sweep(self):
        x=assess_choch(direction="bearish",liquidity_swept=False,opposite_direction_movement=True,htf_poi_present=True,htf_poi_timeframe="H4",trend_relation="pro_trend")
        self.assertFalse(x.valid_book_conditions)
        self.assertEqual(x.status,"LIQUIDITY_SWEEP_MISSING")
    def test_choch_requires_opposite_movement(self):
        x=assess_choch(direction="bullish",liquidity_swept=True,opposite_direction_movement=False,htf_poi_present=True,htf_poi_timeframe="H4",trend_relation="pro_trend")
        self.assertEqual(x.status,"OPPOSITE_MOVEMENT_MISSING")
    def test_choch_requires_15m_or_higher_poi(self):
        x=assess_choch(direction="bullish",liquidity_swept=True,opposite_direction_movement=True,htf_poi_present=True,htf_poi_timeframe="M5",trend_relation="counter_trend")
        self.assertFalse(x.valid_book_conditions)
        self.assertEqual(x.status,"HTF_POI_REQUIRED")
    def test_choch_m15_qualifies(self):
        x=assess_choch(direction="bearish",liquidity_swept=True,opposite_direction_movement=True,htf_poi_present=True,htf_poi_timeframe="M15",trend_relation="pro_trend")
        self.assertTrue(x.valid_book_conditions)
    def test_missing_poi_fails(self):
        x=assess_choch(direction="bearish",liquidity_swept=True,opposite_direction_movement=True,htf_poi_present=False,htf_poi_timeframe="H4",trend_relation="pro_trend")
        self.assertFalse(x.valid_book_conditions)

if __name__ == "__main__": unittest.main()
