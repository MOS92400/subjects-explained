import unittest
from structures import *
from index import Index


class Array(unittest.TestCase):
    def test_it_grows_and_keeps_order(self):
        a = DynamicArray()
        for i in range(100):
            a.append(i)
        self.assertEqual(len(a), 100)
        self.assertEqual(list(a), list(range(100)))

    def test_doubling_keeps_the_copying_small(self):
        a = DynamicArray()
        for i in range(1000):
            a.append(i)
        # Doubling copies fewer than two items per append, however many are added:
        # 1 + 2 + 4 + ... never passes twice the last term.
        self.assertLess(a.copies, 2 * 1000)
        big = DynamicArray()
        for i in range(8000):
            big.append(i)
        self.assertLess(big.copies / 8000, 2)

    def test_reading_outside_is_refused(self):
        a = DynamicArray()
        a.append(1)
        with self.assertRaises(IndexError):
            a[1]
        with self.assertRaises(IndexError):
            a[-1]


class Table(unittest.TestCase):
    def test_it_stores_and_finds(self):
        t = HashTable()
        t.put("one", 1)
        t.put("two", 2)
        self.assertEqual(t.get("one"), 1)
        self.assertIsNone(t.get("three"))
        self.assertIn("two", t)
        self.assertNotIn("three", t)

    def test_putting_the_same_key_twice_replaces_it(self):
        t = HashTable()
        t.put("x", 1)
        t.put("x", 2)
        self.assertEqual(t.get("x"), 2)
        self.assertEqual(len(t), 1)

    def test_it_grows_so_the_buckets_stay_short(self):
        t = HashTable(buckets=4)
        for i in range(400):
            t.put(f"key{i}", i)
        self.assertEqual(len(t), 400)
        self.assertGreater(len(t.buckets), 4)
        self.assertLess(t.longest_bucket, 8)
        self.assertEqual(t.get("key399"), 399)

    def test_everything_survives_the_growing(self):
        t = HashTable(buckets=2)
        for i in range(50):
            t.put(i, i * i)
        self.assertEqual(sorted(t.items()), [(i, i * i) for i in range(50)])

    def test_a_value_of_none_is_not_a_missing_key(self):
        t = HashTable()
        t.put("here", None)
        self.assertIn("here", t)


class Letters(unittest.TestCase):
    def setUp(self):
        self.trie = Trie()
        for word in ("car", "cart", "carton", "cat", "dog", "do"):
            self.trie.add(word)

    def test_it_knows_its_words(self):
        self.assertIn("cart", self.trie)
        self.assertNotIn("ca", self.trie)      # a prefix is not a word
        self.assertIn("do", self.trie)

    def test_prefixes_come_back_in_order(self):
        self.assertEqual(self.trie.starting_with("car"), ["car", "cart", "carton"])
        self.assertEqual(self.trie.starting_with("d"), ["do", "dog"])

    def test_an_unknown_prefix_gives_nothing(self):
        self.assertEqual(self.trie.starting_with("zz"), [])

    def test_the_limit_is_respected(self):
        self.assertEqual(len(self.trie.starting_with("c", limit=2)), 2)


class Heaps(unittest.TestCase):
    def test_it_always_gives_the_smallest(self):
        h = Heap()
        for v in (5, 1, 9, 3, 7, 2):
            h.push(v)
        self.assertEqual([h.pop() for _ in range(6)], [1, 2, 3, 5, 7, 9])

    def test_an_empty_heap_is_refused(self):
        with self.assertRaises(IndexError):
            Heap().pop()

    def test_top_n_matches_a_full_sort(self):
        pairs = [(7, "g"), (2, "b"), (9, "i"), (4, "d"), (1, "a"), (8, "h")]
        self.assertEqual(top_n(pairs, 3), sorted(pairs, reverse=True)[:3])

    def test_asking_for_more_than_there_is(self):
        pairs = [(1, "a"), (2, "b")]
        self.assertEqual(top_n(pairs, 10), [(2, "b"), (1, "a")])


class Queue(unittest.TestCase):
    def test_both_ends_work(self):
        d = Deque()
        d.push_back(2)
        d.push_back(3)
        d.push_front(1)
        self.assertEqual(len(d), 3)
        self.assertEqual(d.pop_front(), 1)
        self.assertEqual(d.pop_back(), 3)
        self.assertEqual(d.pop_front(), 2)
        self.assertEqual(len(d), 0)

    def test_an_empty_deque_is_refused(self):
        d = Deque()
        with self.assertRaises(IndexError):
            d.pop_front()
        with self.assertRaises(IndexError):
            d.pop_back()

    def test_filling_and_emptying_leaves_it_clean(self):
        d = Deque()
        for i in range(50):
            d.push_back(i)
        for _ in range(50):
            d.pop_front()
        self.assertIsNone(d.first)
        self.assertIsNone(d.last)
        self.assertEqual(len(d), 0)


class TheIndex(unittest.TestCase):
    def setUp(self):
        self.index = Index()
        self.index.add("One", "The flood water rose fast in the city.")
        self.index.add("Two", "A dam holds the flood back behind a wall.")
        self.index.add("Three", "Rain falls on the city and runs into the drains.")

    def test_it_finds_a_word_in_every_document_holding_it(self):
        titles = [title for _, title in self.index.find("flood")]
        self.assertEqual(sorted(titles), ["One", "Two"])

    def test_an_unknown_word_finds_nothing(self):
        self.assertEqual(self.index.find("elephant"), [])

    def test_searching_is_not_case_sensitive(self):
        self.assertEqual(self.index.find("FLOOD"), self.index.find("flood"))

    def test_all_the_words_must_be_there(self):
        self.assertEqual(self.index.find_all("flood city"), ["One"])
        self.assertEqual(self.index.find_all("flood elephant"), [])

    def test_a_phrase_needs_the_words_next_to_each_other(self):
        self.assertEqual(self.index.find_phrase("flood water"), ["One"])
        self.assertEqual(self.index.find_phrase("water flood"), [])

    def test_a_phrase_cannot_use_a_common_word(self):
        with self.assertRaises(ValueError):
            self.index.find_phrase("the flood")

    def test_suggestions_come_from_the_words_in_the_documents(self):
        self.assertEqual(self.index.suggest("fl"), ["flood"])
        self.assertEqual(self.index.suggest("zz"), [])

    def test_common_words_are_left_out_of_the_index(self):
        self.assertNotIn("the", self.index.where)
        self.assertIn("flood", self.index.where)

    def test_it_remembers_only_the_last_five_searches(self):
        for word in ("a", "b", "c", "d", "e", "f", "g"):
            self.index.find(word)
        self.assertEqual(len(self.index.recent), 5)
        self.assertEqual(self.index.recent.pop_front(), "g")


if __name__ == "__main__":
    unittest.main()
