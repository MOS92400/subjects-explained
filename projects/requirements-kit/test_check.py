import unittest
from pathlib import Path
from check import load, problems, matrix, VAGUE

HERE = Path(__file__).parent


class Reading(unittest.TestCase):
    def setUp(self):
        self.doc = load()

    def test_the_whole_document_is_read(self):
        self.assertEqual(len(self.doc["actors"]), 3)
        self.assertEqual(len(self.doc["use_cases"]), 4)
        self.assertEqual(len(self.doc["requirements"]), 12)
        self.assertEqual(len(self.doc["tests"]), 9)

    def test_lists_inside_an_item_are_read(self):
        uc1 = self.doc["use_cases"][0]
        self.assertEqual(len(uc1["steps"]), 4)
        self.assertEqual(len(uc1["when_it_goes_wrong"]), 2)

    def test_a_bracketed_list_becomes_a_list(self):
        self.assertEqual(self.doc["requirements"][0]["use_cases"], ["UC1"])
        nfr2 = next(r for r in self.doc["requirements"] if r["id"] == "NFR2")
        self.assertEqual(nfr2["use_cases"], ["UC2", "UC4"])


class TheGoodDocument(unittest.TestCase):
    def test_it_passes(self):
        self.assertEqual(problems(load()), [])

    def test_every_requirement_is_in_the_matrix_with_a_test(self):
        rows = matrix(load())
        self.assertEqual(len(rows), 12)
        self.assertTrue(all(row[4] != "NONE" for row in rows))

    def test_every_must_requirement_has_a_use_case(self):
        for r in load()["requirements"]:
            if r["priority"] == "must":
                self.assertTrue(r["use_cases"], r["id"])


class TheBadDocument(unittest.TestCase):
    def setUp(self):
        self.found = [text for _, text in problems(load(HERE / "bad-example.yaml"))]
        self.errors = [t for level, t in problems(load(HERE / "bad-example.yaml"))
                       if level == "error"]

    def says(self, *words):
        return [p for p in self.found if all(w in p for w in words)]

    def test_vague_words_are_caught(self):
        self.assertTrue(self.says("FR1", "user-friendly"))
        self.assertTrue(self.says("FR1", "fast"))

    def test_a_requirement_doing_three_things_is_flagged(self):
        self.assertTrue(self.says("FR2", "two requirements in one"))

    def test_should_instead_of_shall_is_flagged(self):
        self.assertTrue(self.says("FR2", "shall"))

    def test_a_link_to_a_use_case_that_does_not_exist(self):
        self.assertTrue(self.says("FR2", "UC9"))

    def test_a_requirement_from_nowhere(self):
        self.assertTrue(self.says("FR3", "not linked to any use case"))

    def test_an_invented_priority(self):
        self.assertTrue(self.says("FR3", "priority"))

    def test_an_untested_must_requirement_is_an_error(self):
        self.assertTrue([e for e in self.errors if "FR3" in e and "no test" in e])

    def test_a_use_case_with_an_unknown_actor(self):
        self.assertTrue(self.says("UC1", "manager"))

    def test_a_use_case_with_nothing_going_wrong(self):
        self.assertTrue(self.says("UC1", "goes wrong"))

    def test_a_use_case_nobody_built_anything_for(self):
        self.assertTrue(self.says("UC2", "no requirement"))

    def test_a_test_for_a_requirement_that_does_not_exist(self):
        self.assertTrue(self.says("T1", "FR7"))

    def test_the_bad_document_fails_overall(self):
        self.assertGreater(len(self.errors), 5)


class TheWordList(unittest.TestCase):
    def test_a_vague_word_inside_a_longer_word_is_not_flagged(self):
        # "support" is vague, but "supporting wall" in a sentence about walls is not
        # what we are after; the check matches whole words only.
        doc = load()
        doc["requirements"] = [{"id": "X", "text": "The system shall log unsupported codes.",
                                "use_cases": ["UC1"], "priority": "must"}]
        doc["tests"] = [{"id": "TX", "covers": ["X"], "text": "check"}]
        found = [t for _, t in problems(doc)]
        self.assertFalse([f for f in found if "vague" in f])

    def test_the_list_has_no_duplicates(self):
        self.assertEqual(len(VAGUE), len(set(VAGUE)))


if __name__ == "__main__":
    unittest.main()
