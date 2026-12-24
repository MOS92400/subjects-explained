# Index engine

Why is a database fast? Not because it reads quickly, but because of everything it does
not read. This project builds the two parts that make that true: a B-tree index and a
planner that decides when to use it.

```
python3 query.py           # five queries, and the planner choosing for each
python3 -m unittest -v     # the tests
```

## The B-tree

Keys stay sorted and the tree stays wide, so it stays shallow. Fifty thousand keys at
thirty-two to a node is four levels: a lookup reads four nodes instead of fifty thousand
rows. `order` is how many keys fit in a node, and in a real database it is chosen so a
node fills exactly one page of disk. That single decision is why real indexes are so wide.

It also answers ranges, which is the thing a hash table cannot do and the reason databases
use trees at all.

## The planner

For each query it estimates what share of rows will match, then prices two ways of
answering:

- **Read the whole table**, page by page in order. Cheap per page, and the cost never
  changes.
- **Use the index**: walk down the tree, then fetch each matching row from wherever it
  happens to sit. Scattered reads cost several times more than neighbouring ones.

Then it picks the cheaper and says why. The result surprises people: on a query matching
half the table, the index is forty times more expensive than reading everything, and a
database with that index will correctly refuse to use it.

## What the report shows

| Query | Matching rows | Chosen |
| --- | --- | --- |
| one order by id | 1 | index |
| orders on one day | about 60 | index |
| orders in a week | about 400 | scan |
| orders in one city | a sixth of the table | scan |
| half a year of orders | half the table | scan |

An index on a column holding six cities earns almost nothing, which is the practical
lesson: an index costs space, slows every insert, and only pays when few rows match.

## Tests

Nineteen tests. The tree keeps keys sorted however they arrive, stays shallow as it grows,
reads no more nodes than it is deep, handles text keys and ranges, and refuses a node too
small to split. The planner chooses the index for one row in thousands and refuses it for
half the table, and both ways of answering a query return exactly the same rows.

## Limits

Keys only, no deletion, everything in memory, and a cost model with two constants where a
real one has dozens. The shape of the decision is the same.

MIT license.
