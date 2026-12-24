import unittest
from economics import *


class Factors(unittest.TestCase):
    def test_present_worth_of_a_single_amount(self):
        self.assertAlmostEqual(present_worth(0.10, [0, 0, 1210]), 1000, 6)

    def test_a_series_matches_the_long_way(self):
        by_factor = series_present_worth(0.08, 500, 5)
        by_hand = sum(500 / 1.08 ** t for t in range(1, 6))
        self.assertAlmostEqual(by_factor, by_hand, 6)

    def test_zero_interest_is_just_addition(self):
        self.assertAlmostEqual(series_present_worth(0, 500, 5), 2500)
        self.assertAlmostEqual(capital_recovery(0, 1000, 4), 250)

    def test_capital_recovery_and_series_undo_each_other(self):
        payment = capital_recovery(0.09, 10000, 7)
        self.assertAlmostEqual(series_present_worth(0.09, payment, 7), 10000, 6)

    def test_a_gradient_grows_from_zero(self):
        # 0, 100, 200 at 10%: 100/1.1^2 + 200/1.1^3
        self.assertAlmostEqual(gradient_present_worth(0.10, 100, 3),
                               100 / 1.1 ** 2 + 200 / 1.1 ** 3, 6)

    def test_annual_worth_and_present_worth_agree(self):
        flows = [-5000, 1500, 1500, 1500, 1500, 1500]
        a = annual_worth(0.10, flows)
        self.assertAlmostEqual(series_present_worth(0.10, a, 5), present_worth(0.10, flows), 6)

    def test_future_worth_is_the_present_worth_grown(self):
        flows = [-1000, 600, 600]
        self.assertAlmostEqual(future_worth(0.05, flows), present_worth(0.05, flows) * 1.05 ** 2, 6)

    def test_bad_inputs_are_refused(self):
        with self.assertRaises(ValueError):
            series_present_worth(0.1, 100, 2.5)
        with self.assertRaises(ValueError):
            present_worth(-1.5, [100])


class Choosing(unittest.TestCase):
    def test_rate_of_return_makes_present_worth_zero(self):
        flows = [-10000, 3000, 3000, 3000, 3000]
        r = rate_of_return(flows)
        self.assertAlmostEqual(present_worth(r, flows), 0, 6)
        self.assertAlmostEqual(r, 0.0770, 3)

    def test_a_project_that_never_pays_has_no_rate(self):
        # It has a negative root, but a loss is not a rate of return.
        self.assertIsNone(rate_of_return([-100, 10, 10]))

    def test_the_big_project_wins_even_with_a_lower_rate(self):
        # Small: spend 1,000, get 400 a year. Big: spend 10,000, get 3,000 a year.
        small = ("Small", [-1000] + [400] * 5)
        big = ("Big", [-10000] + [3000] * 5)
        self.assertGreater(rate_of_return(small[1]), rate_of_return(big[1]))
        winner, steps = incremental_choice([small, big], 0.10)
        self.assertEqual(winner, "Big")
        self.assertTrue(steps[0][3])

    def test_a_project_below_the_minimum_is_dropped(self):
        poor = ("Poor", [-1000] + [150] * 5)      # about 0%
        good = ("Good", [-1000] + [400] * 5)
        winner, _ = incremental_choice([poor, good], 0.15)
        self.assertEqual(winner, "Good")

    def test_an_option_that_costs_nothing_today_still_counts(self):
        # No money down, so there is no rate of return, but it is still worth having.
        free = ("Free", [0] + [100] * 5)
        self.assertIsNone(rate_of_return(free[1]))
        winner, _ = incremental_choice([free], 0.10)
        self.assertEqual(winner, "Free")

    def test_nothing_passes_when_everything_is_too_weak(self):
        winner, steps = incremental_choice([("A", [-1000, 100, 100])], 0.20)
        self.assertIsNone(winner)
        self.assertEqual(steps, [])


class Inflation(unittest.TestCase):
    def test_the_real_rate_is_below_the_market_rate(self):
        self.assertAlmostEqual(real_rate(0.2168, 0.12), 0.0864, 4)
        self.assertLess(real_rate(0.10, 0.04), 0.10)

    def test_inflating_the_flows_and_the_rate_cancels_out(self):
        flows = [-1000, 400, 400, 400]
        plain = present_worth(0.10, flows)
        market = 1.10 * 1.06 - 1
        inflated = present_worth(market, with_inflation(flows, 0.06))
        self.assertAlmostEqual(plain, inflated, 6)


class Trees(unittest.TestCase):
    def test_a_plain_number_is_its_own_value(self):
        self.assertEqual(decision_tree(500)[0], 500)

    def test_a_chance_is_the_average(self):
        value, _ = decision_tree({"chance": [(0.5, 100), (0.5, 300)]})
        self.assertAlmostEqual(value, 200)

    def test_chances_that_do_not_add_up_are_refused(self):
        with self.assertRaises(ValueError):
            decision_tree({"chance": [(0.5, 100), (0.2, 300)]})

    def test_a_choice_takes_the_best_branch_after_its_cost(self):
        value, name = decision_tree({"choose": [("cheap", 10, 100), ("rich", 150, 300)]})
        self.assertEqual(name, "rich")
        self.assertAlmostEqual(value, 150)

    def test_a_tree_inside_a_tree(self):
        value, name = decision_tree({"choose": [
            ("gamble", 0, {"chance": [(0.5, 0), (0.5, 100)]}),
            ("sure thing", 0, 60)]})
        self.assertEqual(name, "sure thing")
        self.assertAlmostEqual(value, 60)


if __name__ == "__main__":
    unittest.main()
