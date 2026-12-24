# The design

The code is in `library.py`. This file explains the decisions behind it, which is the
part a design course is really asking for.

## The classes

```
Item ──┬── Book          21 days,  0.20 a day,  2 renewals
       ├── Dvd            7 days,  1.00 a day,  1 renewal
       ├── Magazine       3 days,  0.50 a day,  0 renewals
       └── Reference      cannot leave the building

Member ─── Staff          20 items instead of 5, never blocked by a fine

Loan       one item, one member, a due date, a return date
Money      whole cents
Library    holds everything and enforces every rule
```

A loan is its own class rather than a field on the item or the member, because it belongs
to neither. It has its own dates and its own history, and the library keeps old loans
after the item comes back.

## Why the rules live in Library and nowhere else

The first version of this put each rule where it seemed to belong: the member counted his
own items, the item knew whether it was out, the loan decided whether it could be renewed.
Every rule that touched two objects then had to be written twice, and the two copies drifted.

Now `Library` owns the rules and the other classes own their own data. `Member` knows what
it is owed and nothing about loans. `Item` knows its loan length and nothing about who has
it. To read every rule about borrowing you read one method, `Library.borrow`.

## Why the kinds of item are subclasses

`Book`, `Dvd`, `Magazine` and `Reference` differ only in three class attributes. The rest
of the system never asks what kind of item it holds: it calls `item.due_date(today)` and
`item.fine_for(days)`. Adding a new kind, an e-reader say, is four lines and changes
nothing else. A field named `kind` with `if` statements scattered around would have needed
a new branch in every one of them.

`Reference` is the case that shows this works. It is an item with a loan length of zero,
and `Library.borrow` refuses it with a rule that reads naturally.

## Why Money exists

Because `0.1 + 0.2` is not `0.3`. Fines add up over months and a cent lost per fine is a
real difference in the accounts at the end of the year. `Money` holds whole cents and
refuses half a cent. There is a test that adds ten ten-pence fines and checks the result
is exactly one pound.

## What is not here

No database, no interface, no users or passwords. Loans live in a list in memory. Saving
them would mean one more class between `Library` and storage, not a change to the rules.
That separation is the reason the rules are in one place.
