# Drug screen

Before anyone makes a compound, a medicinal chemist asks whether it could ever work as a
pill. This project reads a molecule from its SMILES text and runs those checks, with no
chemistry library at all.

```
python3 compare.py         # eight molecules through the filters
python3 -m unittest -v     # the tests
```

## Reading a molecule

SMILES writes a molecule as a line of text: `CC(=O)Oc1ccccc1C(=O)O` is aspirin. The reader
in `molecule.py` follows branches and ring closures, understands double and triple bonds,
charges and aromatic atoms, and works the hidden hydrogens back from how many bonds each
atom has made. From that it gets the formula, the mass, the donors and acceptors, the
rotatable bonds and the rings.

The tests check it against published values: aspirin comes out C9H8O4 at 180.16, caffeine
C8H10N4O2 at 194.19, atorvastatin C33H35FN2O5 at 558.64.

## The filters

- **Lipinski's rule of five**: mass under 500, logP under 5, at most 5 donors and 10
  acceptors. A guideline drawn from the drugs that worked, not a law.
- **Veber's rules**: a floppy molecule with too many rotatable bonds absorbs badly.
- **Ligand efficiency**: binding strength divided by the number of heavy atoms. A small
  molecule binding moderately well often beats a big one binding tightly, because there is
  room left to improve it.

## What the table shows

Aspirin, paracetamol, caffeine, coumarin and nifedipine pass. Ibuprofen is flagged for
being too greasy. Atorvastatin breaks two rules and is sold anyway, which is the point:
the rules describe a tendency, not a gate. The last molecule is a peptide and breaks
almost everything, because peptides are real drugs that are simply not swallowed as pills.

## Honest about the numbers

The logP here is a sum over atoms. It gets the ranking roughly right and the value wrong:
aspirin's published logP is 1.19 and this gives 1.48; ibuprofen is overestimated enough to
be flagged. The real method fits hundreds of fragments. Use this to compare molecules,
never to report a number.

## A bug the tests caught

The first version counted every single bond as rotatable, including the bonds inside a
ring, which cannot turn. A test comparing a chain of eight carbons with a ring of eight
found it: the ring scored higher than the chain. With the fix, aspirin gives 3 and
ibuprofen 4, which are the published counts.

MIT license.
