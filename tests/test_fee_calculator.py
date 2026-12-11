
import unittest

from decimal import Decimal

from fee_calculator import calculate_fee


class TestFeeCalculator(unittest.TestCase):

    def test_fee_for_10_dollars(self):
        self.assertEqual(
            calculate_fee(10),
            Decimal("2.00")
        )

    def test_fee_for_50_dollars(self):
        self.assertEqual(
            calculate_fee(50),
            Decimal("2.00")
        )

    def test_fee_for_66_67_dollars(self):
        self.assertEqual(
            calculate_fee(66.67),
            Decimal("2.00")
        )

    def test_fee_for_100_dollars(self):
        self.assertEqual(
            calculate_fee(100),
            Decimal("3.00")
        )

    def test_fee_for_1000_dollars(self):
        self.assertEqual(
            calculate_fee(1000),
            Decimal("30.00")
        )


if __name__ == "__main__":
    unittest.main()