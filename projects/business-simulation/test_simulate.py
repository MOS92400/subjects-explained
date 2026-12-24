import math
import unittest
from simulate import *


class RandomNumbers(unittest.TestCase):
    def test_the_same_seed_gives_the_same_numbers(self):
        a = [Stream(5).exponential(3) for _ in range(3)]
        b = [Stream(5).exponential(3) for _ in range(3)]
        self.assertEqual(a, b)

    def test_different_seeds_differ(self):
        self.assertNotEqual(Stream(1).exponential(3), Stream(2).exponential(3))

    def test_exponential_has_the_mean_it_was_given(self):
        s = Stream(3)
        values = [s.exponential(4) for _ in range(20000)]
        self.assertAlmostEqual(sum(values) / len(values), 4, delta=0.15)
        self.assertTrue(all(v >= 0 for v in values))

    def test_triangular_stays_between_its_ends_and_leans_to_the_mode(self):
        s = Stream(4)
        values = [s.triangular(2, 4, 10) for _ in range(20000)]
        self.assertGreaterEqual(min(values), 2)
        self.assertLessEqual(max(values), 10)
        self.assertAlmostEqual(sum(values) / len(values), (2 + 4 + 10) / 3, delta=0.1)

    def test_normal_has_the_mean_and_spread_it_was_given(self):
        s = Stream(6)
        values = [s.normal(50, 8) for _ in range(20000)]
        mean = sum(values) / len(values)
        sd = math.sqrt(sum((v - mean) ** 2 for v in values) / len(values))
        self.assertAlmostEqual(mean, 50, delta=0.3)
        self.assertAlmostEqual(sd, 8, delta=0.3)

    def test_pick_follows_its_weights(self):
        s = Stream(8)
        counts = {"a": 0, "b": 0}
        for _ in range(10000):
            counts[s.pick([(0.8, "a"), (0.2, "b")])] += 1
        self.assertAlmostEqual(counts["a"] / 10000, 0.8, delta=0.02)

    def test_impossible_settings_are_refused(self):
        with self.assertRaises(ValueError):
            Stream(1).exponential(0)
        with self.assertRaises(ValueError):
            Stream(1).triangular(5, 2, 8)


class TheBranch(unittest.TestCase):
    def test_a_quiet_branch_has_almost_no_queue(self):
        r = Branch(4, 6, (3, 4, 5), seed=2).run()
        self.assertLess(r["average_wait"], 0.5)
        self.assertLess(r["desk_use"], 0.3)

    def test_a_busy_branch_builds_a_queue(self):
        quiet = Branch(2, 10, (4, 6, 8), seed=2).run()
        busy = Branch(2, 22, (4, 6, 8), seed=2).run()
        self.assertGreater(busy["average_wait"], quiet["average_wait"])
        self.assertGreater(busy["longest_queue"], quiet["longest_queue"])

    def test_more_desks_mean_shorter_waits(self):
        waits = [Branch(d, 28, (3, 6, 14), seed=3).run()["average_wait"] for d in (2, 3, 4, 5)]
        self.assertEqual(waits, sorted(waits, reverse=True))

    def test_desk_use_is_a_share_between_zero_and_one(self):
        for desks in (1, 3, 6):
            r = Branch(desks, 20, (3, 5, 9), seed=4).run()
            self.assertTrue(0 <= r["desk_use"] <= 1)

    def test_nobody_is_lost_when_the_queue_is_empty(self):
        r = Branch(5, 5, (2, 3, 4), seed=5, patience=10).run()
        self.assertEqual(r["lost"], 0)

    def test_impatient_customers_leave_when_it_is_busy(self):
        patient = Branch(2, 26, (4, 7, 12), seed=6, patience=60).run()
        hasty = Branch(2, 26, (4, 7, 12), seed=6, patience=3).run()
        self.assertGreater(hasty["lost"], patient["lost"])
        self.assertLess(hasty["average_wait"], patient["average_wait"])

    def test_the_branch_stops_taking_customers_at_closing_time(self):
        # Enough desks for the work: the last customer leaves soon after closing.
        r = Branch(4, 20, (3, 5, 8), seed=7).run()
        self.assertGreater(r["closed_at"], 8 * 60 - 30)
        self.assertLess(r["closed_at"], 8 * 60 + 30)

    def test_a_branch_that_cannot_keep_up_finishes_long_after_closing(self):
        # 30 an hour at 8 minutes each needs four desks. With two, the queue never clears.
        r = Branch(2, 30, (5, 8, 12), seed=7).run()
        self.assertGreater(r["closed_at"], 8 * 60 + 120)
        self.assertGreater(r["longest_queue"], 20)

    def test_the_same_seed_gives_the_same_day(self):
        self.assertEqual(Branch(3, 20, (3, 5, 8), seed=9).run(),
                         Branch(3, 20, (3, 5, 8), seed=9).run())

    def test_a_branch_needs_a_desk(self):
        with self.assertRaises(ValueError):
            Branch(0, 10, (1, 2, 3))


class Reading(unittest.TestCase):
    def test_replication_gives_one_value_per_run(self):
        runs = replicate(lambda seed: Branch(3, 20, (3, 5, 8), seed=seed), runs=12)
        self.assertEqual(len(runs["average_wait"]), 12)
        self.assertGreater(len(set(runs["average_wait"])), 1)

    def test_the_interval_holds_the_mean_and_narrows_with_more_runs(self):
        few = summary([s["average_wait"] for s in
                       [Branch(3, 24, (3, 6, 10), seed=s).run() for s in range(1, 6)]])
        many = summary([s["average_wait"] for s in
                        [Branch(3, 24, (3, 6, 10), seed=s).run() for s in range(1, 41)]])
        self.assertLess(few["low"], few["mean"])
        self.assertLess(many["high"] - many["low"], few["high"] - few["low"])

    def test_one_value_has_no_spread(self):
        self.assertEqual(summary([4.0]), {"mean": 4.0, "sd": 0.0, "low": 4.0, "high": 4.0})

    def test_monte_carlo_gives_a_spread_around_its_average(self):
        m = monte_carlo(runs=4000)
        self.assertLess(m["worst_5_percent"], m["average"])
        self.assertGreater(m["best_5_percent"], m["average"])
        self.assertTrue(0 <= m["chance_of_loss"] <= 1)


if __name__ == "__main__":
    unittest.main()
