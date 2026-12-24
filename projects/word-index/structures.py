"""Data structures built by hand, then used for something real.

Python already has a dict and a list. Writing these anyway is the point: you
cannot choose the right structure until you know what each one costs.
"""


class DynamicArray:
    """A list that grows. Doubling the room is why appending is cheap on average."""

    def __init__(self):
        self.room = 1
        self.count = 0
        self.slots = [None]
        self.copies = 0          # Counted so the cost can be shown, not claimed.

    def append(self, value):
        if self.count == self.room:
            self.room *= 2
            bigger = [None] * self.room
            for i in range(self.count):
                bigger[i] = self.slots[i]
                self.copies += 1
            self.slots = bigger
        self.slots[self.count] = value
        self.count += 1

    def __getitem__(self, i):
        if not 0 <= i < self.count:
            raise IndexError(i)
        return self.slots[i]

    def __len__(self):
        return self.count

    def __iter__(self):
        return (self.slots[i] for i in range(self.count))


class HashTable:
    """Keys to values, with a list in each bucket for the collisions."""

    def __init__(self, buckets=8):
        self.buckets = [[] for _ in range(buckets)]
        self.count = 0
        self.collisions = 0

    def _home(self, key):
        return hash(key) % len(self.buckets)

    def _grow(self):
        old = self.buckets
        self.buckets = [[] for _ in range(len(old) * 2)]
        self.count = 0
        for bucket in old:
            for key, value in bucket:
                self.put(key, value)

    def put(self, key, value):
        bucket = self.buckets[self._home(key)]
        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket[i] = (key, value)
                return
        if bucket:
            self.collisions += 1
        bucket.append((key, value))
        self.count += 1
        # Past one key per bucket on average, lookups start to slow down.
        if self.count > len(self.buckets):
            self._grow()

    def get(self, key, default=None):
        for k, value in self.buckets[self._home(key)]:
            if k == key:
                return value
        return default

    def __contains__(self, key):
        return self.get(key, _MISSING) is not _MISSING

    def __len__(self):
        return self.count

    def items(self):
        for bucket in self.buckets:
            yield from bucket

    @property
    def longest_bucket(self):
        return max(len(b) for b in self.buckets)


_MISSING = object()


class Trie:
    """A tree of letters. Finds every word starting with a prefix without searching them all."""

    def __init__(self):
        self.children = {}
        self.is_word = False

    def add(self, word):
        node = self
        for letter in word:
            node = node.children.setdefault(letter, Trie())
        node.is_word = True

    def __contains__(self, word):
        node = self._walk(word)
        return node is not None and node.is_word

    def starting_with(self, prefix, limit=10):
        node = self._walk(prefix)
        if node is None:
            return []
        out = []
        stack = [(prefix, node)]
        while stack and len(out) < limit:
            text, here = stack.pop()
            if here.is_word:
                out.append(text)
            for letter in sorted(here.children, reverse=True):
                stack.append((text + letter, here.children[letter]))
        return sorted(out)

    def _walk(self, text):
        node = self
        for letter in text:
            node = node.children.get(letter)
            if node is None:
                return None
        return node


class Heap:
    """A smallest-first heap, used here to keep the top N without sorting everything."""

    def __init__(self):
        self.items = []

    def push(self, item):
        self.items.append(item)
        i = len(self.items) - 1
        while i and self.items[(i - 1) // 2] > self.items[i]:
            parent = (i - 1) // 2
            self.items[i], self.items[parent] = self.items[parent], self.items[i]
            i = parent

    def pop(self):
        if not self.items:
            raise IndexError("The heap is empty.")
        top = self.items[0]
        last = self.items.pop()
        if self.items:
            self.items[0] = last
            i = 0
            while True:
                small, left, right = i, 2 * i + 1, 2 * i + 2
                for child in (left, right):
                    if child < len(self.items) and self.items[child] < self.items[small]:
                        small = child
                if small == i:
                    break
                self.items[i], self.items[small] = self.items[small], self.items[i]
                i = small
        return top

    def __len__(self):
        return len(self.items)


def top_n(pairs, n):
    """The n biggest, kept with a heap of size n instead of sorting everything."""
    heap = Heap()
    for count, word in pairs:
        heap.push((count, word))
        if len(heap) > n:
            heap.pop()                 # Drops the smallest, so the big ones stay.
    out = []
    while len(heap):
        out.append(heap.pop())
    return out[::-1]


class Deque:
    """A double-ended queue on a doubly linked list: both ends cost the same."""

    class Node:
        __slots__ = ("value", "before", "after")

        def __init__(self, value):
            self.value = value
            self.before = self.after = None

    def __init__(self):
        self.first = self.last = None
        self.count = 0

    def push_back(self, value):
        node = self.Node(value)
        if self.last is None:
            self.first = self.last = node
        else:
            node.before, self.last.after = self.last, node
            self.last = node
        self.count += 1

    def push_front(self, value):
        node = self.Node(value)
        if self.first is None:
            self.first = self.last = node
        else:
            node.after, self.first.before = self.first, node
            self.first = node
        self.count += 1

    def pop_front(self):
        if self.first is None:
            raise IndexError("The deque is empty.")
        node = self.first
        self.first = node.after
        if self.first is None:
            self.last = None
        else:
            self.first.before = None
        self.count -= 1
        return node.value

    def pop_back(self):
        if self.last is None:
            raise IndexError("The deque is empty.")
        node = self.last
        self.last = node.before
        if self.last is None:
            self.first = None
        else:
            self.last.after = None
        self.count -= 1
        return node.value

    def __len__(self):
        return self.count
