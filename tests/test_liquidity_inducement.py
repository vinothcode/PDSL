import unittest
from python.liquidity_inducement import mark_equal_liquidity, evaluate_liquidity_sweep, assess_inducement, range_expansion_note

class LiquidityInducementTests(unittest.TestCase):
    def test_exact_equal_highs(self):
        x=mark_equal_liquidity(side="buyside",level=110,member_prices=[110,110]); self.assertEqual(x.side,"buyside")
    def test_exact_equal_lows(self):
        x=mark_equal_liquidity(side="sellside",level=90,member_prices=[90,90,90]); self.assertEqual(len(x.member_prices),3)
    def test_approximate_requires_manual_group(self):
        with self.assertRaises(ValueError): mark_equal_liquidity(side="buyside",level=110,member_prices=[110,110.1])
    def test_manual_group(self):
        x=mark_equal_liquidity(side="buyside",level=110,member_prices=[110,110.1],manually_grouped=True); self.assertTrue(x.manually_grouped)
    def test_buyside_sweep_and_opposite_impulse(self):
        x=mark_equal_liquidity(side="buyside",level=110,member_prices=[110,110])
        y=evaluate_liquidity_sweep(liquidity=x,observed_sweep_price=111,opposite_impulse_confirmed=True,sweep_count_in_range=2)
        self.assertTrue(y.swept); self.assertTrue(y.stronger_orderblock_confluence)
    def test_sellside_not_swept(self):
        x=mark_equal_liquidity(side="sellside",level=90,member_prices=[90,90])
        y=evaluate_liquidity_sweep(liquidity=x,observed_sweep_price=91,opposite_impulse_confirmed=True)
        self.assertFalse(y.swept)
    def test_intact_inducement(self):
        x=assess_inducement(poi_direction="demand",poi_low=80,poi_high=82,liquidity_level=85,inducement_preceded_poi=True,inducement_swept=False,new_extreme_created=False,poi_touched_before_new_extreme=None)
        self.assertEqual(x.state,"intact")
    def test_swept_without_poi_touch(self):
        x=assess_inducement(poi_direction="demand",poi_low=80,poi_high=82,liquidity_level=85,inducement_preceded_poi=True,inducement_swept=True,new_extreme_created=True,poi_touched_before_new_extreme=False)
        self.assertEqual(x.state,"swept_without_poi_touch")
    def test_touch_before_new_extreme_uncertain(self):
        x=assess_inducement(poi_direction="supply",poi_low=120,poi_high=122,liquidity_level=118,inducement_preceded_poi=True,inducement_swept=True,new_extreme_created=True,poi_touched_before_new_extreme=True)
        self.assertEqual(x.state,"uncertain")
    def test_no_inducement(self):
        x=assess_inducement(poi_direction="demand",poi_low=80,poi_high=82,liquidity_level=None,inducement_preceded_poi=False,inducement_swept=False,new_extreme_created=False,poi_touched_before_new_extreme=None)
        self.assertEqual(x.state,"not_present")
    def test_range_observation(self):
        self.assertIn("2–4",range_expansion_note(3))

if __name__ == "__main__": unittest.main()
