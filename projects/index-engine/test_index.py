import random
import unittest
from btree import BTree
from planner import Table, plan, run, selectivity, PAGE_ROWS
from query import build


class Tree(unittest.TestCase):
    def test_what_goes_in_comes_out(self):
        tree = BTree(4)
        for key in (5, 1, 9, 3, 7):
            tree.add(key, f"row{key}")
        for key in (5, 1, 9, 3, 7):
            self.assertEqual(tree.find(key), [f"row{key}"])

    def test_a_missing_key_gives_nothing(self):
        tree = BTree(4)
        tree.add(1, "a")
        self.assertEqual(tree.find(99), [])

    def test_the_same_key_twice_keeps_both_rows(self):
        tree = BTree(4)
        tree.add(7, "first")
        tree.add(7, "second")
        self.assertEqual(tree.find(7), ["first", "second"])

    def test_the_keys_stay_sorted_however_they_arrive(self):
        keys = list(range(200))
        shuffled = keys[:]
        random.Random(1).shuffle(shuffled)
        tree = BTree(4)
        for k in shuffled:
            tree.add(k, k)
        self.assertEqual(tree.in_order(), keys)
        self.assertEqual(tree.count(), 200)

    def test_the_tree_stays_shallow(self):
        tree = BTree(32)
        for i in range(50000):
            tree.add(i, i)
        # 50,000 keys, 32 to a node: four levels, not fifty thousand steps.
        self.assertLessEqual(tree.height, 5)

    def test_a_wider_node_makes_a_shallower_tree(self):
        narrow, wide = BTree(3), BTree(64)
        for i in range(5000):
            narrow.add(i, i)
            wide.add(i, i)
        self.assertGreater(narrow.height, wide.height)

    def test_a_lookup_reads_about_as_many_nodes_as_the_tree_is_deep(self):
        tree = BTree(16)
        for i in range(10000):
            tree.add(i, i)
        before = tree.nodes_read
        tree.find(7777)
        self.assertLessEqual(tree.nodes_read - before, tree.height)

    def test_a_range_gives_everything_between_the_two_keys(self):
        tree = BTree(4)
        for i in range(100):
            tree.add(i, i)
        self.assertEqual(sorted(tree.range(10, 20)), list(range(10, 21)))
        self.assertEqual(tree.range(200, 300), [])
        self.assertEqual(tree.range(20, 10), [])

    def test_a_range_over_everything_finds_everything(self):
        tree = BTree(5)
        keys = list(range(500))
        random.Random(2).shuffle(keys)
        for k in keys:
            tree.add(k, k)
        self.assertEqual(sorted(tree.range(-1, 1000)), sorted(keys))

    def test_text_keys_work_too(self):
        tree = BTree(4)
        for word in ("pear", "apple", "fig", "date", "plum"):
            tree.add(word, word)
        self.assertEqual(tree.in_order(), ["apple", "date", "fig", "pear", "plum"])
        self.assertEqual(sorted(tree.range("c", "g")), ["date", "fig"])

    def test_a_node_that_is_too_small_is_refused(self):
        with self.assertRaises(ValueError):
            BTree(2)


class Planning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = build(4000, seed=9)
        cls.table.add_index("id")
        cls.table.add_index("city")
        cls.table.add_index("day")

    def test_one_row_out_of_thousands_uses_the_index(self):
        self.assertEqual(plan(self.table, "id", 1234)["chosen"], "index")

    def test_half_the_table_is_read_in_order(self):
        self.assertEqual(plan(self.table, "day", 1, 182)["chosen"], "scan")

    def test_a_column_with_no_index_can_only_be_scanned(self):
        decision = plan(self.table, "total", 100, 200)
        self.assertEqual(decision["chosen"], "scan")
        self.assertEqual(decision["index_cost"], float("inf"))

    def test_both_ways_give_the_same_rows(self):
        by_plan, _ = run(self.table, "day", 200)
        by_hand = [r for r in self.table.rows if r["day"] == 200]
        self.assertEqual(by_plan, by_hand)

    def test_a_range_gives_the_same_rows_either_way(self):
        by_plan, _ = run(self.table, "day", 100, 104)
        by_hand = [r for r in self.table.rows if 100 <= r["day"] <= 104]
        self.assertEqual(by_plan, by_hand)

    def test_the_share_of_rows_is_estimated_sensibly(self):
        share = selectivity(self.table, "city", "Luxor")
        self.assertAlmostEqual(share, 1 / 6, delta=0.02)
        self.assertAlmostEqual(selectivity(self.table, "day", 1, 365), 1.0, delta=0.01)

    def test_the_narrower_the_query_the_more_the_index_is_worth(self):
        narrow = plan(self.table, "day", 200, 201)
        wide = plan(self.table, "day", 1, 300)
        self.assertLess(narrow["index_cost"], wide["index_cost"])

    def test_pages_are_counted_correctly(self):
        self.assertEqual(Table("t", [{}] * (PAGE_ROWS * 3)).pages, 3)
        self.assertEqual(Table("t", [{}] * (PAGE_ROWS * 3 + 1)).pages, 4)
        self.assertEqual(Table("t", []).pages, 1)


if __name__ == "__main__":
    unittest.main()
