"""Reading a molecule from its SMILES text and measuring what a chemist measures.

SMILES writes a molecule as a line of text: CC(=O)Oc1ccccc1C(=O)O is aspirin.
This reads the subset that covers ordinary drug molecules, with no library.
"""
import re

# Mass of one atom, in grams per mole, rounded the way a textbook rounds it.
MASS = {"H": 1.008, "C": 12.011, "N": 14.007, "O": 15.999, "F": 18.998,
        "P": 30.974, "S": 32.06, "Cl": 35.45, "Br": 79.904, "I": 126.904}

# How many bonds each atom normally makes, used to count the hidden hydrogens.
BONDS = {"C": 4, "N": 3, "O": 2, "S": 2, "P": 3,
         "F": 1, "Cl": 1, "Br": 1, "I": 1}

TOKEN = re.compile(r"Cl|Br|[BCNOPSFIbcnops]|\[[^\]]+\]|[0-9]|%\d\d|[()=#\-+/\\@]|.")


class Atom:
    __slots__ = ("symbol", "aromatic", "bonds", "charge", "explicit_h")

    def __init__(self, symbol, aromatic=False, charge=0, explicit_h=None):
        self.symbol = symbol
        self.aromatic = aromatic
        self.charge = charge
        self.explicit_h = explicit_h
        self.bonds = []        # (other atom index, order)

    @property
    def used(self):
        return sum(order for _, order in self.bonds)


class Molecule:
    def __init__(self, smiles):
        self.smiles = smiles
        self.atoms = []
        self._read(smiles)

    # ---------- reading the text ----------

    def _read(self, smiles):
        if not smiles or not smiles.strip():
            raise ValueError("Give a SMILES string.")
        branches, rings, previous, order = [], {}, None, 1
        for token in TOKEN.findall(smiles):
            if token == "(":
                if previous is None:
                    raise ValueError("A branch cannot open before an atom.")
                branches.append(previous)
            elif token == ")":
                if not branches:
                    raise ValueError("A branch closes that never opened.")
                previous = branches.pop()
            elif token in "=#":
                order = 2 if token == "=" else 3
            elif token in "-/\\+@":
                continue
            elif token.isdigit() or token.startswith("%"):
                number = token.lstrip("%")
                if number in rings:
                    self._join(rings.pop(number), previous, order)
                    order = 1
                else:
                    rings[number] = previous
            else:
                index = self._atom(token)
                if previous is not None:
                    self._join(previous, index, order)
                order = 1
                previous = index
        if branches:
            raise ValueError("A branch was opened and never closed.")
        if rings:
            raise ValueError(f"Ring {sorted(rings)[0]} was opened and never closed.")
        if not self.atoms:
            raise ValueError("No atoms were found in that string.")

    def _atom(self, token):
        charge, explicit_h = 0, None
        if token.startswith("["):
            inside = token[1:-1]
            charge = inside.count("+") - inside.count("-")
            h = re.search(r"H(\d*)", inside)
            if h:
                explicit_h = int(h.group(1) or 1)
            token = re.match(r"[A-Za-z][a-z]?", re.sub(r"^\d+", "", inside)).group(0)
        aromatic = token[0].islower()
        symbol = token.capitalize()
        if symbol not in MASS:
            raise ValueError(f"This reader does not know the atom {symbol}.")
        self.atoms.append(Atom(symbol, aromatic, charge, explicit_h))
        return len(self.atoms) - 1

    def _join(self, a, b, order):
        if a is None or b is None:
            raise ValueError("A bond needs two atoms.")
        self.atoms[a].bonds.append((b, order))
        self.atoms[b].bonds.append((a, order))

    # ---------- counting what a chemist counts ----------

    def hydrogens(self, atom):
        """Hydrogens that SMILES leaves out, worked back from the bonds made."""
        if atom.explicit_h is not None:
            return atom.explicit_h
        normal = BONDS.get(atom.symbol)
        if normal is None:
            return 0
        # An aromatic atom shares one bond and a half with each neighbour; in
        # this simple model that costs it one extra bond.
        used = atom.used + (1 if atom.aromatic else 0)
        return max(0, normal + atom.charge - used)

    @property
    def formula(self):
        counts = {}
        for atom in self.atoms:
            counts[atom.symbol] = counts.get(atom.symbol, 0) + 1
            h = self.hydrogens(atom)
            if h:
                counts["H"] = counts.get("H", 0) + h
        order = ["C", "H"] + sorted(k for k in counts if k not in ("C", "H"))
        return "".join(f"{s}{counts[s] if counts[s] > 1 else ''}"
                       for s in order if s in counts)

    @property
    def mass(self):
        total = 0.0
        for atom in self.atoms:
            total += MASS[atom.symbol] + self.hydrogens(atom) * MASS["H"]
        return round(total, 3)

    @property
    def heavy_atoms(self):
        return len(self.atoms)

    @property
    def hydrogen_bond_donors(self):
        """N or O carrying a hydrogen: the groups that give a hydrogen bond."""
        return sum(1 for a in self.atoms
                   if a.symbol in ("N", "O") and self.hydrogens(a) > 0)

    @property
    def hydrogen_bond_acceptors(self):
        """Every N and O, the rule of five's rough count."""
        return sum(1 for a in self.atoms if a.symbol in ("N", "O"))

    @property
    def rotatable_bonds(self):
        """Single bonds between two atoms that each hold other heavy atoms.

        More of them means a floppier molecule, which usually binds less well.
        """
        count = 0
        seen = set()
        for i, atom in enumerate(self.atoms):
            for j, order in atom.bonds:
                pair = (min(i, j), max(i, j))
                if pair in seen or order != 1:
                    continue
                seen.add(pair)
                other = self.atoms[j]
                # A bond inside a ring cannot turn: the ring holds it.
                if self.in_ring(i, j):
                    continue
                if len(atom.bonds) > 1 and len(other.bonds) > 1:
                    count += 1
        return count

    def in_ring(self, a, b):
        """True when the two atoms are still joined without using this bond."""
        seen, stack = {a}, [a]
        while stack:
            here = stack.pop()
            for other, _ in self.atoms[here].bonds:
                if (here, other) == (a, b) or (here, other) == (b, a):
                    continue
                if other == b:
                    return True
                if other not in seen:
                    seen.add(other)
                    stack.append(other)
        return False

    @property
    def rings(self):
        """Rings counted from the bonds: edges minus atoms plus pieces."""
        edges = sum(len(a.bonds) for a in self.atoms) // 2
        return edges - len(self.atoms) + self._pieces()

    def _pieces(self):
        seen, pieces = set(), 0
        for start in range(len(self.atoms)):
            if start in seen:
                continue
            pieces += 1
            stack = [start]
            while stack:
                here = stack.pop()
                if here in seen:
                    continue
                seen.add(here)
                stack.extend(j for j, _ in self.atoms[here].bonds if j not in seen)
        return pieces

    @property
    def aromatic_rings(self):
        return sum(1 for a in self.atoms if a.aromatic) // 6
