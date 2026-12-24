import unittest
from work import *


class TheWork(unittest.TestCase):
    def test_the_prime_count_is_right(self):
        self.assertEqual(count_primes(10), 4)        # 2 3 5 7
        self.assertEqual(count_primes(100), 25)
        self.assertEqual(count_primes(1), 0)
        self.assertEqual(count_primes(2), 1)

    def test_the_crunch_is_the_same_every_time(self):
        self.assertEqual(crunch(1000), crunch(1000))
        self.assertNotEqual(crunch(1000), crunch(2000))

    def test_every_way_of_running_it_gives_the_same_answer(self):
        jobs = [1000, 5000, 20000]
        plain = one_core(jobs)
        self.assertEqual(with_threads(jobs, 2), plain)
        self.assertEqual(with_processes(jobs, 2), plain)

    def test_splitting_loses_nothing(self):
        items = list(range(23))
        pieces = chunk(items, 4)
        self.assertEqual(sum(pieces, []), items)
        self.assertEqual(len(pieces), 4)
        self.assertLessEqual(max(len(p) for p in pieces) - min(len(p) for p in pieces), 1)

    def test_splitting_more_ways_than_there_are_items(self):
        pieces = chunk([1, 2], 5)
        self.assertEqual(sum(pieces, []), [1, 2])
        self.assertTrue(all(pieces))

    def test_zero_pieces_is_refused(self):
        with self.assertRaises(ValueError):
            chunk([1, 2], 0)


class Waiting(unittest.TestCase):
    def test_threads_make_waiting_much_shorter(self):
        waits = [0.2] * 6
        _, slow = timed(waiting_one_at_a_time, waits)
        _, fast = timed(waiting_with_threads, waits, 6)
        self.assertGreater(slow, 1.1)        # six waits of 0.2 one after another
        self.assertLess(fast, slow / 2)


class Limits(unittest.TestCase):
    def test_work_that_splits_perfectly_scales_perfectly(self):
        self.assertAlmostEqual(amdahl(0, 8), 8)

    def test_work_that_cannot_be_split_never_speeds_up(self):
        self.assertAlmostEqual(amdahl(1, 1000), 1)

    def test_a_serial_quarter_caps_everything_at_four_times(self):
        self.assertAlmostEqual(amdahl(0.25, 10**9), 4, places=5)
        self.assertLess(amdahl(0.25, 64), 4)

    def test_more_workers_never_make_it_slower_in_this_model(self):
        values = [amdahl(0.1, w) for w in (1, 2, 4, 8, 16)]
        self.assertEqual(values, sorted(values))

    def test_efficiency_falls_as_workers_are_added(self):
        first = efficiency(amdahl(0.1, 2), 2)
        later = efficiency(amdahl(0.1, 16), 16)
        self.assertGreater(first, later)

    def test_impossible_settings_are_refused(self):
        with self.assertRaises(ValueError):
            amdahl(1.5, 4)
        with self.assertRaises(ValueError):
            amdahl(0.5, 0)


class SharedState(unittest.TestCase):
    def test_the_lock_always_gives_the_right_total(self):
        for _ in range(3):
            got, should = no_race(threads=4, each=20000)
            self.assertEqual(got, should)

    def test_widening_the_window_always_loses_additions(self):
        got, should = race(threads=4, each=1500, widen=True)
        self.assertLess(got, should)

    def test_the_unlocked_counter_can_never_be_too_high(self):
        # It may be right by luck, but a lost update can only lose.
        got, should = race(threads=4, each=20000)
        self.assertLessEqual(got, should)
        self.assertGreater(got, 0)


class MapReduce(unittest.TestCase):
    def test_counting_one_text(self):
        self.assertEqual(count_words("The cat, the hat."), {"the": 2, "cat": 1, "hat": 1})

    def test_merging_adds_the_parts(self):
        self.assertEqual(merge([{"a": 2, "b": 1}, {"a": 3}]), {"a": 5, "b": 1})
        self.assertEqual(merge([]), {})

    def test_in_parallel_it_gives_the_same_as_in_one_piece(self):
        texts = ["one two three", "two three", "three"]
        self.assertEqual(word_count(texts, 2), count_words(" ".join(texts)))


if __name__ == "__main__":
    unittest.main()
