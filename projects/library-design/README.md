# Library design

A lending system for a library: books, DVDs, magazines and reference items, members and
staff, loans, renewals, reservations and fines. Written to show object-oriented design
rather than to be a finished product.

```
python3 desk.py          # a day at the lending desk
python3 -m unittest -v   # the tests
```

Read [DESIGN.md](DESIGN.md) for the decisions: why the rules live in one class, why the
kinds of item are subclasses, and why money is never a float.

## What the rules are

- Each kind of item has its own loan length, fine and renewal limit. Reference items never
  leave the building.
- A member holds five items, staff twenty. A member owing more than ten pounds cannot
  borrow until they pay; staff are not blocked.
- A late return is charged per day, at the rate of that kind of item.
- An item can be renewed until its limit, but not if it is already late, and not if
  someone is waiting for it.
- Reservations are a queue. When the item comes back it goes to whoever is first, and
  anyone else is refused.

## Tests

Twenty-seven tests, grouped the way the rules are: money, kinds of item, borrowing,
returning, renewing, reserving, and the library as a whole. They check the awkward cases,
not the easy ones: ten ten-pence fines come to exactly one pound, returning early is never
a fine, a waiting reader blocks a renewal, and the second person in the queue cannot jump
ahead of the first.

MIT license.
