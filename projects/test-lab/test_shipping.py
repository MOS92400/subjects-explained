"""Tests written with the techniques a testing course teaches, not at random.

Each class is one technique, so you can see what each one finds.
"""
import unittest
from shipping import Parcel, price, days, ZONES, FREE_OVER, MAX_WEIGHT


def box(weight=2.0, sides=(20, 20, 20)):
    return Parcel(weight, *sides)


class EquivalencePartitions(unittest.TestCase):
    """One case per group of inputs that should behave the same way."""

    def test_a_valid_parcel_is_accepted(self):
        p = box(5, (30, 20, 10))
        self.assertEqual(p.weight, 5)
        self.assertEqual(p.sides, [10, 20, 30])

    def test_weight_at_or_below_zero_is_refused(self):
        for bad in (0, -1, -0.001):
            with self.subTest(bad), self.assertRaises(ValueError):
                Parcel(bad, 10, 10, 10)

    def test_a_side_at_or_below_zero_is_refused(self):
        with self.assertRaises(ValueError):
            Parcel(1, 10, 0, 10)

    def test_something_that_is_not_a_number_is_refused(self):
        for bad in ("5", None, [2]):
            with self.subTest(bad), self.assertRaises(TypeError):
                Parcel(bad, 10, 10, 10)

    def test_every_zone_has_a_price_and_an_unknown_one_is_refused(self):
        for zone in ZONES:
            self.assertGreater(price(box(), zone), 0)
        with self.assertRaises(ValueError):
            price(box(), "moon")


class BoundaryValues(unittest.TestCase):
    """The values just below, at, and just above each limit."""

    def test_the_weight_limit(self):
        Parcel(MAX_WEIGHT, 10, 10, 10)                 # exactly at the limit: fine
        Parcel(MAX_WEIGHT - 0.01, 10, 10, 10)
        with self.assertRaises(ValueError):
            Parcel(MAX_WEIGHT + 0.01, 10, 10, 10)

    def test_the_free_shipping_limit(self):
        p = box()
        self.assertGreater(price(p, "local", FREE_OVER - 0.01), 0)
        self.assertEqual(price(p, "local", FREE_OVER), 0)
        self.assertEqual(price(p, "local", FREE_OVER + 1), 0)

    def test_the_oversize_limit_on_one_side(self):
        self.assertFalse(box(1, (100, 10, 10)).is_oversized)     # exactly 100: not over
        self.assertTrue(box(1, (100.1, 10, 10)).is_oversized)

    def test_the_oversize_limit_on_the_three_sides(self):
        self.assertFalse(box(1, (80, 60, 60)).is_oversized)      # exactly 200
        self.assertTrue(box(1, (80, 60, 60.1)).is_oversized)

    def test_the_insurance_floor(self):
        # 1% of the order, but never below 15, so the two meet at 1500.
        plain = price(box(), "local", 1400)
        self.assertAlmostEqual(price(box(), "local", 1400, insured=True), plain + 15, 2)
        self.assertAlmostEqual(price(box(), "local", 1600, insured=True), plain + 16, 2)


class DecisionTable(unittest.TestCase):
    """Every combination of the three switches that change the price."""

    def table(self, zone, value, express, insured):
        return price(box(3, (30, 30, 30)), zone, value, express, insured)

    def test_all_eight_combinations_behave_as_the_rules_say(self):
        cases = [
            # zone, order, express, insured, what must be true
            ("local", 100, False, False, "plain"),
            ("local", 100, True, False, "costs more than plain"),
            ("local", 100, False, True, "costs more than plain"),
            ("local", 3000, False, False, "free"),
            ("local", 3000, True, False, "costs more than plain"),
            ("local", 3000, False, True, "insurance only"),
            ("world", 3000, False, False, "costs more than plain"),
            ("world", 3000, True, True, "costs more than plain"),
        ]
        plain = self.table("local", 100, False, False)
        for zone, value, express, insured, expected in cases:
            got = self.table(zone, value, express, insured)
            with self.subTest(f"{zone} {value} express={express} insured={insured}"):
                if expected == "plain":
                    self.assertAlmostEqual(got, plain)
                elif expected == "free":
                    self.assertEqual(got, 0)
                elif expected == "insurance only":
                    self.assertAlmostEqual(got, 30.0)       # 1% of 3000
                else:
                    self.assertGreater(got, plain)

    def test_a_big_order_abroad_is_not_free(self):
        self.assertGreater(price(box(), "world", 5000), 0)

    def test_express_cancels_free_shipping(self):
        self.assertGreater(price(box(), "local", 5000, express=True), 0)


class Paths(unittest.TestCase):
    """One test for each branch in the code, so no line is left unvisited."""

    def test_a_heavy_small_parcel_is_charged_by_its_weight(self):
        p = box(10, (20, 20, 20))                 # volumetric 1.6 kg
        self.assertEqual(p.chargeable_weight, 10)

    def test_a_light_big_parcel_is_charged_by_its_size(self):
        p = box(1, (60, 50, 40))                  # volumetric 24 kg
        self.assertAlmostEqual(p.chargeable_weight, 24)

    def test_an_oversized_parcel_costs_sixty_more(self):
        normal = price(box(1, (90, 50, 50)), "local")
        over = price(box(1, (110, 50, 50)), "local")
        self.assertAlmostEqual(over - normal, 60 * 1.0 + 12 * (110 - 90) * 50 * 50 / 5000, 2)

    def test_a_negative_order_value_is_refused(self):
        with self.assertRaises(ValueError):
            price(box(), "local", -5)

    def test_express_halves_the_days_but_never_below_one(self):
        self.assertEqual(days("world"), 14)
        self.assertEqual(days("world", express=True), 7)
        self.assertEqual(days("local", express=True), 1)


class Arithmetic(unittest.TestCase):
    """Prices worked out by hand, so a change in the formula is noticed."""

    def test_a_simple_national_parcel(self):
        # 25 + 12 x 2 = 49, times 1.8 for national = 88.20
        self.assertAlmostEqual(price(box(2, (20, 20, 20)), "national"), 88.20, 2)

    def test_express_adds_three_quarters(self):
        plain = price(box(2, (20, 20, 20)), "national")
        self.assertAlmostEqual(price(box(2, (20, 20, 20)), "national", express=True),
                               round(plain * 1.75, 2), 2)

    def test_the_price_never_falls_when_the_parcel_grows(self):
        last = 0
        for weight in (0.5, 1, 2, 5, 10, 20, 30):
            now = price(box(weight), "regional")
            self.assertGreaterEqual(now, last)
            last = now

    def test_a_farther_zone_never_costs_less(self):
        prices = [price(box(4), z) for z in ("local", "national", "regional", "world")]
        self.assertEqual(prices, sorted(prices))

    def test_the_price_is_rounded_to_the_cent(self):
        value = price(box(1.337, (17, 13, 11)), "regional")
        self.assertEqual(value, round(value, 2))


if __name__ == "__main__":
    unittest.main()
