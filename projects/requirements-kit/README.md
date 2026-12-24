# Requirements kit

Requirements documents are written in Word, reviewed by people, and then they drift. This
one is written as data and checked by a program, so the mechanical mistakes are caught
every time instead of sometimes.

```
python3 check.py           # the matrix and the problems found
python3 -m unittest -v     # the tests
```

## What is in the document

`requirements.yaml` holds a small parcel tracking system: three actors with their goals,
four use cases with their steps and what happens when they go wrong, twelve requirements
split into functional and non-functional, and nine tests.

## What the checker finds

- **Vague words.** "user-friendly", "fast", "handle", "as appropriate". A requirement with
  one of these cannot be tested, so nobody can say whether it was met.
- **Requirements doing several things at once.** They cannot pass or fail as one, so they
  get split.
- **"should" where "shall" was meant.** One is a requirement, the other is a wish.
- **Requirements from nowhere**, linked to no use case. If no user needs it, why build it?
- **Use cases nobody built anything for.** A story with no requirement is a story.
- **Missing tests**, which are errors for a must and warnings for the rest. An unknown
  priority counts as a must, so a typo cannot hide a missing test.
- **Links that point at nothing**: a requirement naming a use case that does not exist, or
  a test covering a requirement that was deleted.
- **Use cases with no failure case**, because every real one has at least one.

## The traceability matrix

The table `check.py` prints is the thing an audit asks for: each requirement, where it
came from, and how it is checked. Building it from the document means it cannot be out of
date, which is the usual problem with a matrix kept in a separate spreadsheet.

## Two documents

`requirements.yaml` passes with nothing found. `bad-example.yaml` is written the way
documents usually arrive and gets caught on all of the points above. The tests check each
one by name, so the checker itself is held down.

The YAML is read by a forty-line reader in `check.py`, so nothing has to be installed.
It handles the subset used here, not all of YAML.

MIT license.
