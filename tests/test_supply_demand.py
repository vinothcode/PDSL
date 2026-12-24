import unittest

from python.supply_demand import (
    Candle, build_supply_demand_poi, is_book_preferred_poi,
)


class SupplyDemandTests(unittest.TestCase):
    def test_demand_standard_body_to_low(self):
        gate = build_supply_demand_poi(
            direction="demand",
            candle_before_momentum=Candle(open=10, high=11, low=8, close=9),
            momentum_confirmed=True, creates_new_structure=True,
            inducement_intact=True)
        self.assertTrue(gate.ready)
        self.assertEqual((gate.result.zone_low, gate.result.zone_high), (8, 10))
        self.assertEqual(gate.result.quality, "best_book_criteria")

    def test_supply_standard_high_to_body(self):
        gate = build_supply_demand_poi(
            direction="supply",
            candle_before_momentum=Candle(open=9, high=12, low=8, close=11),
            momentum_confirmed=True, creates_new_structure=True,
            inducement_intact=True)
        self.assertTrue(gate.ready)
        self.assertEqual((gate.result.zone_low, gate.result.zone_high), (9, 12))

    def test_demand_wick_only_is_explicit(self):
        gate = build_supply_demand_poi(
            direction="demand",
            candle_before_momentum=Candle(open=10, high=11, low=8, close=9),
            momentum_confirmed=True, creates_new_structure=False,
            inducement_intact=True, use_wick_only=True)
        self.assertEqual((gate.result.zone_low, gate.result.zone_high), (8, 9))
        self.assertEqual(gate.result.boundary_method, "wick_only")

    def test_supply_wick_only_is_explicit(self):
        gate = build_supply_demand_poi(
            direction="supply",
            candle_before_momentum=Candle(open=9, high=12, low=8, close=11),
            momentum_confirmed=True, creates_new_structure=False,
            inducement_intact=True, use_wick_only=True)
        self.assertEqual((gate.result.zone_low, gate.result.zone_high), (11, 12))

    def test_momentum_required(self):
        gate = build_supply_demand_poi(
            direction="demand",
            candle_before_momentum=Candle(10, 11, 8, 9),
            momentum_confirmed=False, creates_new_structure=True,
            inducement_intact=True)
        self.assertFalse(gate.ready)
        self.assertEqual(gate.status, "MOMENTUM_NOT_CONFIRMED")

    def test_wrong_candle_direction_rejected(self):
        gate = build_supply_demand_poi(
            direction="demand",
            candle_before_momentum=Candle(9, 12, 8, 11),
            momentum_confirmed=True, creates_new_structure=True,
            inducement_intact=True)
        self.assertFalse(gate.ready)
        self.assertEqual(gate.status, "INVALID_SOURCE_CANDLE")

    def test_best_poi_requires_both_structure_and_inducement(self):
        gate = build_supply_demand_poi(
            direction="supply",
            candle_before_momentum=Candle(9, 12, 8, 11),
            momentum_confirmed=True, creates_new_structure=True,
            inducement_intact=False)
        self.assertEqual(gate.result.quality, "other_qualified_zone")
        self.assertFalse(is_book_preferred_poi(gate.result))

    def test_unmitigated_is_recorded_not_inferred(self):
        gate = build_supply_demand_poi(
            direction="demand",
            candle_before_momentum=Candle(10, 11, 8, 9),
            momentum_confirmed=True, creates_new_structure=True,
            inducement_intact=True, unmitigated=None)
        self.assertIsNone(gate.result.unmitigated)

    def test_invalid_ohlc_rejected(self):
        gate = build_supply_demand_poi(
            direction="demand",
            candle_before_momentum=Candle(10, 7, 8, 9),
            momentum_confirmed=True, creates_new_structure=True,
            inducement_intact=True)
        self.assertFalse(gate.ready)


if __name__ == "__main__":
    unittest.main()
