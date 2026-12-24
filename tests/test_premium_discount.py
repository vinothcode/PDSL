import unittest

from python.premium_discount import calculate_premium_discount, book_pricing_context


class PremiumDiscountTests(unittest.TestCase):
    def test_bullish_midpoint_and_discount(self):
        gate = calculate_premium_discount(
            trend="bullish", impulse_start=100, impulse_end=120,
            current_price=108, structure_break_confirmed=True)
        self.assertTrue(gate.ready)
        self.assertEqual(gate.result.midpoint_50, 110)
        self.assertEqual(gate.result.pricing, "discount")

    def test_bullish_premium(self):
        gate = calculate_premium_discount(
            trend="bullish", impulse_start=100, impulse_end=120,
            current_price=115, structure_break_confirmed=True)
        self.assertEqual(gate.result.pricing, "premium")

    def test_equilibrium(self):
        gate = calculate_premium_discount(
            trend="bullish", impulse_start=100, impulse_end=120,
            current_price=110, structure_break_confirmed=True)
        self.assertEqual(gate.result.pricing, "equilibrium")

    def test_bearish_midpoint_and_premium(self):
        gate = calculate_premium_discount(
            trend="bearish", impulse_start=120, impulse_end=100,
            current_price=115, structure_break_confirmed=True)
        self.assertEqual(gate.result.midpoint_50, 110)
        self.assertEqual(gate.result.pricing, "premium")

    def test_requires_confirmed_structure_break(self):
        gate = calculate_premium_discount(
            trend="bullish", impulse_start=100, impulse_end=120,
            current_price=108, structure_break_confirmed=False)
        self.assertFalse(gate.ready)
        self.assertIsNone(gate.result)

    def test_rejects_wrong_bullish_endpoint_order(self):
        gate = calculate_premium_discount(
            trend="bullish", impulse_start=120, impulse_end=100,
            current_price=108, structure_break_confirmed=True)
        self.assertFalse(gate.ready)

    def test_book_context_is_not_an_entry_signal(self):
        note = book_pricing_context("bullish", "discount")
        self.assertIn("separate setup/execution conditions", note)


if __name__ == "__main__":
    unittest.main()
