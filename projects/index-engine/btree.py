"""A B-tree index and a cost model, the two things a database uses to be fast.

A database is fast because of what it does not read. This shows how.
"""


class Node:
    __slots__ = ("keys", "rows", "children", "leaf")

    def __init__(self, leaf=True):
        self.keys = []          # sorted
        self.rows = []          # for a leaf: the row ids under each key
        self.children = []      # for a branch
        self.leaf = leaf


class BTree:
    """Keys stay sorted and the tree stays shallow, so a lookup reads few nodes.

    `order` is how many keys a node holds. In a real database it is chosen so a
    node fills exactly one page of disk, which is why real trees are so wide
    and only three or four levels deep over millions of rows.
    """

    def __init__(self, order=4):
        if order < 3:
            raise ValueError("A node must hold at least three keys.")
        self.order = order
        self.root = Node(leaf=True)
        self.nodes_read = 0          # Counted so the cost can be shown.

    # ---------- reading ----------

    def find(self, key):
        node, _ = self._descend(key)
        at = self._slot(node.keys, key)
        if at < len(node.keys) and node.keys[at] == key:
            return node.rows[at]
        return []

    def range(self, low, high):
        """Every row between two keys. This is what an index is really for."""
        if low > high:
            return []
        out = []
        self._gather(self.root, low, high, out)
        return out

    def _gather(self, node, low, high, out):
        self.nodes_read += 1
        if node.leaf:
            for key, rows in zip(node.keys, node.rows):
                if low <= key <= high:
                    out.extend(rows)
            return
        for i, key in enumerate(node.keys):
            if low <= key:
                self._gather(node.children[i], low, high, out)
            if low <= key <= high:
                out.extend(node.rows[i])
            if key > high:
                return
        if node.keys and node.keys[-1] <= high:
            self._gather(node.children[-1], low, high, out)

    def _descend(self, key):
        node, path = self.root, []
        while True:
            self.nodes_read += 1
            if node.leaf:
                return node, path
            at = self._slot(node.keys, key)
            if at < len(node.keys) and node.keys[at] == key:
                return node, path
            path.append((node, at))
            node = node.children[at]

    @staticmethod
    def _slot(keys, key):
        """Binary search: the position where this key belongs."""
        low, high = 0, len(keys)
        while low < high:
            middle = (low + high) // 2
            if keys[middle] < key:
                low = middle + 1
            else:
                high = middle
        return low

    # ---------- writing ----------

    def add(self, key, row):
        node, path = self._descend(key)
        at = self._slot(node.keys, key)
        if at < len(node.keys) and node.keys[at] == key:
            node.rows[at].append(row)
            return
        node.keys.insert(at, key)
        node.rows.insert(at, [row])
        self._split_if_full(node, path)

    def _split_if_full(self, node, path):
        while len(node.keys) > self.order:
            middle = len(node.keys) // 2
            up_key, up_rows = node.keys[middle], node.rows[middle]
            right = Node(leaf=node.leaf)
            right.keys = node.keys[middle + 1:]
            right.rows = node.rows[middle + 1:]
            node.keys = node.keys[:middle]
            node.rows = node.rows[:middle]
            if not node.leaf:
                right.children = node.children[middle + 1:]
                node.children = node.children[:middle + 1]
            if not path:
                new_root = Node(leaf=False)
                new_root.keys = [up_key]
                new_root.rows = [up_rows]
                new_root.children = [node, right]
                self.root = new_root
                return
            parent, at = path.pop()
            parent.keys.insert(at, up_key)
            parent.rows.insert(at, up_rows)
            parent.children.insert(at + 1, right)
            node = parent

    # ---------- what it looks like ----------

    @property
    def height(self):
        height, node = 1, self.root
        while not node.leaf:
            node = node.children[0]
            height += 1
        return height

    def count(self):
        total = [0]

        def walk(node):
            total[0] += len(node.keys)
            for child in node.children:
                walk(child)
        walk(self.root)
        return total[0]

    def in_order(self):
        out = []

        def walk(node):
            if node.leaf:
                out.extend(node.keys)
                return
            for i, key in enumerate(node.keys):
                walk(node.children[i])
                out.append(key)
            walk(node.children[-1])
        walk(self.root)
        return out
