"""A search index for a pile of text, built on the structures in structures.py."""
import re
from structures import DynamicArray, Deque, HashTable, Trie, top_n

STOP = {"the", "a", "an", "and", "or", "of", "to", "in", "is", "it", "that", "for",
        "on", "as", "with", "was", "at", "by", "be", "this", "are", "from"}


class Index:
    def __init__(self):
        self.documents = DynamicArray()
        self.where = HashTable()       # word -> list of (document number, position)
        self.words = Trie()
        self.recent = Deque()          # the last searches, newest first

    @staticmethod
    def split(text):
        return [w.lower() for w in re.findall(r"[A-Za-z']+", text)]

    def add(self, title, text):
        number = len(self.documents)
        self.documents.append((title, text))
        for position, word in enumerate(self.split(text)):
            if word in STOP:
                continue
            found = self.where.get(word)
            if found is None:
                found = []
                self.where.put(word, found)
                self.words.add(word)
            found.append((number, position))
        return number

    def find(self, word):
        """Every document holding this word, best first."""
        self.remember(word)
        hits = HashTable()
        for number, _ in self.where.get(word.lower(), []):
            hits.put(number, (hits.get(number) or 0) + 1)
        pairs = [(count, self.documents[number][0]) for number, count in hits.items()]
        return top_n(pairs, 10)

    def find_all(self, text):
        """Documents holding every one of these words."""
        self.remember(text)
        words = [w for w in self.split(text) if w not in STOP]
        if not words:
            return []
        sets = [{n for n, _ in self.where.get(w, [])} for w in words]
        both = set.intersection(*sets) if sets else set()
        return sorted(self.documents[n][0] for n in both)

    def find_phrase(self, text):
        """Documents where these words stand next to each other, in order."""
        self.remember(text)
        words = self.split(text)
        if not words:
            return []
        common = [w for w in words if w in STOP]
        if common:
            # Common words are left out of the index to keep it small, so a phrase
            # cannot be matched through one. This is the price of that decision.
            raise ValueError(f"Phrase search cannot use common words: {', '.join(common)}")
        places = [self.where.get(w, []) for w in words]
        if any(not p for p in places):
            return []
        out = set()
        for number, start in places[0]:
            if all((number, start + step) in set(places[step])
                   for step in range(1, len(words))):
                out.add(number)
        return sorted(self.documents[n][0] for n in out)

    def suggest(self, prefix, limit=5):
        return self.words.starting_with(prefix.lower(), limit)

    def remember(self, text):
        self.recent.push_front(text)
        while len(self.recent) > 5:
            self.recent.pop_back()

    def commonest(self, n=5):
        return top_n([(len(places), word) for word, places in self.where.items()], n)
