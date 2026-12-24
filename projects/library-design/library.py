"""A library lending system, designed object by object.

The design is the point here. Each class owns one idea and its own rules, so no
other class has to know how it works inside. The comments say why, not what.
"""
from datetime import date, timedelta


class Money:
    """Kept in whole cents. Floats lose money: 0.1 + 0.2 is not 0.3."""

    __slots__ = ("cents",)

    def __init__(self, cents=0):
        if cents != int(cents):
            raise ValueError("Money is kept in whole cents.")
        self.cents = int(cents)

    @classmethod
    def pounds(cls, amount):
        return cls(round(amount * 100))

    def __add__(self, other):
        return Money(self.cents + other.cents)

    def __sub__(self, other):
        return Money(self.cents - other.cents)

    def __eq__(self, other):
        return isinstance(other, Money) and self.cents == other.cents

    def __lt__(self, other):
        return self.cents < other.cents

    def __hash__(self):
        return hash(self.cents)

    def __repr__(self):
        return f"{self.cents / 100:.2f}"


class Item:
    """Anything the library lends. Each kind decides its own loan length and fine.

    This is where inheritance earns its place: the rest of the system never asks
    what kind of item it is holding.
    """

    loan_days = 21
    fine_per_day = Money(20)
    max_renewals = 2

    def __init__(self, item_id, title, author=""):
        if not str(item_id).strip() or not str(title).strip():
            raise ValueError("An item needs an id and a title.")
        self.id = str(item_id)
        self.title = title
        self.author = author

    def due_date(self, borrowed_on):
        return borrowed_on + timedelta(days=self.loan_days)

    def fine_for(self, days_late):
        return Money(self.fine_per_day.cents * max(0, days_late))

    def __repr__(self):
        return f"{type(self).__name__}({self.id}: {self.title})"


class Book(Item):
    pass


class Dvd(Item):
    loan_days = 7
    fine_per_day = Money(100)
    max_renewals = 1


class Reference(Item):
    """Stays in the building, so it can never be borrowed at all."""
    loan_days = 0
    max_renewals = 0


class Magazine(Item):
    loan_days = 3
    fine_per_day = Money(50)
    max_renewals = 0


class Member:
    """A person with a card. Knows nothing about loans: the library tracks those."""

    max_items = 5
    fine_limit = Money(1000)        # Above ten pounds owed, no more borrowing.

    def __init__(self, member_id, name):
        if not str(name).strip():
            raise ValueError("A member needs a name.")
        self.id = str(member_id)
        self.name = name
        self.owed = Money(0)

    def charge(self, amount):
        self.owed = self.owed + amount

    def pay(self, amount):
        if amount.cents <= 0:
            raise ValueError("A payment must be above zero.")
        if self.owed < amount:
            raise ValueError("That is more than this member owes.")
        self.owed = self.owed - amount
        return self.owed


class Staff(Member):
    """Staff keep items longer and more of them, and are never blocked by a fine."""
    max_items = 20
    fine_limit = Money(100000)


class Loan:
    def __init__(self, item, member, borrowed_on):
        self.item = item
        self.member = member
        self.borrowed_on = borrowed_on
        self.due = item.due_date(borrowed_on)
        self.returned_on = None
        self.renewals = 0

    def days_late(self, today):
        end = self.returned_on or today
        return max(0, (end - self.due).days)

    def is_overdue(self, today):
        return self.returned_on is None and today > self.due


class LibraryError(Exception):
    """Raised when a rule says no. The message is for the person at the desk."""


class Library:
    """Holds the items, the members and the loans, and enforces the rules.

    Every rule lives here, in one place, instead of being spread through the
    other classes. That is the decision this design rests on.
    """

    def __init__(self):
        self.items, self.members = {}, {}
        self.loans = []
        self.reservations = {}      # item id -> list of member ids, in order

    def add(self, thing):
        shelf = self.items if isinstance(thing, Item) else self.members
        if thing.id in shelf:
            raise LibraryError(f"{thing.id} is already registered.")
        shelf[thing.id] = thing
        return thing

    def open_loan(self, item_id):
        return next((l for l in self.loans
                     if l.item.id == item_id and l.returned_on is None), None)

    def loans_of(self, member_id):
        return [l for l in self.loans
                if l.member.id == member_id and l.returned_on is None]

    def borrow(self, item_id, member_id, today=None):
        today = today or date.today()
        item, member = self._find(item_id, member_id)
        if item.loan_days == 0:
            raise LibraryError(f"{item.title} cannot leave the building.")
        if self.open_loan(item_id):
            raise LibraryError(f"{item.title} is already out.")
        if len(self.loans_of(member_id)) >= member.max_items:
            raise LibraryError(f"{member.name} already has {member.max_items} items.")
        if not member.owed < member.fine_limit:
            raise LibraryError(f"{member.name} owes {member.owed} and must pay first.")
        waiting = self.reservations.get(item_id, [])
        if waiting and waiting[0] != member_id:
            raise LibraryError(f"{item.title} is reserved for someone else.")
        if waiting:
            waiting.pop(0)
        loan = Loan(item, member, today)
        self.loans.append(loan)
        return loan

    def give_back(self, item_id, today=None):
        today = today or date.today()
        loan = self.open_loan(item_id)
        if loan is None:
            raise LibraryError("That item is not out on loan.")
        loan.returned_on = today
        fine = loan.item.fine_for(loan.days_late(today))
        if fine.cents:
            loan.member.charge(fine)
        return fine

    def renew(self, item_id, today=None):
        today = today or date.today()
        loan = self.open_loan(item_id)
        if loan is None:
            raise LibraryError("That item is not out on loan.")
        if loan.renewals >= loan.item.max_renewals:
            raise LibraryError(f"{loan.item.title} cannot be renewed again.")
        if self.reservations.get(item_id):
            raise LibraryError("Someone else is waiting for this item.")
        if loan.is_overdue(today):
            raise LibraryError("Return it first: it is already late.")
        loan.renewals += 1
        loan.due = loan.due + timedelta(days=loan.item.loan_days)
        return loan.due

    def reserve(self, item_id, member_id):
        self._find(item_id, member_id)
        queue = self.reservations.setdefault(item_id, [])
        if member_id in queue:
            raise LibraryError("That member is already waiting for this item.")
        queue.append(member_id)
        return len(queue)

    def overdue(self, today=None):
        today = today or date.today()
        return [l for l in self.loans if l.is_overdue(today)]

    def _find(self, item_id, member_id):
        if item_id not in self.items:
            raise LibraryError(f"No item with id {item_id}.")
        if member_id not in self.members:
            raise LibraryError(f"No member with id {member_id}.")
        return self.items[item_id], self.members[member_id]
