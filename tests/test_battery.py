import unittest

from core.battery import Battery


class TestBattery(unittest.TestCase):

    def setUp(self):
        self.battery = Battery(100.0)

    def test_initial_capacity(self):
        self.assertEqual(self.battery.remaining, 100.0)

    def test_energy_consumption(self):
        self.battery.consume(30.0)
        self.assertEqual(self.battery.remaining, 70.0)

    def test_insufficient_energy(self):
        self.assertFalse(self.battery.consume(110.0))

    def test_recharge(self):
        self.battery.consume(70.0)
        self.battery.recharge()

        self.assertEqual(self.battery.remaining, 100.0)
        self.assertEqual(self.battery.recharge_count, 1)

    def test_multiple_recharges(self):
        for _ in range(3):
            self.battery.consume(50.0)
            self.battery.recharge()

        self.assertEqual(self.battery.recharge_count, 3)

    def test_battery_percentage(self):
        self.battery.consume(25.0)
        self.assertAlmostEqual(self.battery.percentage, 75.0)

    def test_empty_battery(self):
        self.battery.consume(100.0)

        self.assertEqual(self.battery.remaining, 0.0)
        self.assertFalse(self.battery.can_travel(1.0))

    def test_negative_consumption(self):
        with self.assertRaises(ValueError):
            self.battery.consume(-10.0)

    def test_invalid_capacity(self):
        with self.assertRaises(ValueError):
            Battery(0)

    def test_unnecessary_recharge(self):
        self.battery.recharge()
        self.assertEqual(self.battery.recharge_count, 0)


if __name__ == "__main__":
    unittest.main()