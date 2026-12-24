"""The filters a medicinal chemist runs before anyone makes the compound."""
from molecule import Molecule, MASS

# A rough logP: each kind of atom adds or removes a little water-hating character.
# The real method fits hundreds of fragments; this keeps the idea and the sign.
CONTRIBUTION = {"C": 0.36, "N": -0.9, "O": -0.76, "S": 0.3, "P": -0.4,
                "F": 0.25, "Cl": 0.7, "Br": 0.9, "I": 1.1}
AROMATIC_BONUS = 0.12
HYDROGEN = 0.12


def logp(mol):
    """How much the molecule prefers oil to water. Too low and it never gets in."""
    total = -0.4
    for atom in mol.atoms:
        total += CONTRIBUTION.get(atom.symbol, 0)
        total += AROMATIC_BONUS if atom.aromatic else 0
        total += HYDROGEN * mol.hydrogens(atom)
    return round(total, 2)


def lipinski(mol):
    """Lipinski's rule of five: a drug swallowed as a pill usually obeys these.

    It is a guideline from looking at drugs that worked, not a law. Plenty of
    real drugs break one rule.
    """
    checks = {
        "mass under 500": mol.mass <= 500,
        "logP under 5": logp(mol) <= 5,
        "at most 5 donors": mol.hydrogen_bond_donors <= 5,
        "at most 10 acceptors": mol.hydrogen_bond_acceptors <= 10,
    }
    return checks, sum(1 for ok in checks.values() if not ok)


def veber(mol):
    """Veber's rules: a floppy molecule with a big polar surface absorbs badly."""
    return {
        "at most 10 rotatable bonds": mol.rotatable_bonds <= 10,
        "at most 12 N and O": mol.hydrogen_bond_acceptors <= 12,
    }


def ligand_efficiency(mol, potency_nm):
    """How much binding each heavy atom buys.

    A big molecule that binds well may be worse than a small one that binds
    almost as well, because there is nowhere left to improve it.
    """
    import math
    if potency_nm <= 0:
        raise ValueError("A potency must be above zero.")
    # Free energy of binding at body temperature, in kJ/mol, then per atom.
    energy = -8.314e-3 * 310 * math.log(potency_nm * 1e-9)
    return round(energy / mol.heavy_atoms, 3)


def report(name, smiles, potency_nm=None):
    mol = Molecule(smiles)
    checks, broken = lipinski(mol)
    out = {
        "name": name,
        "formula": mol.formula,
        "mass": mol.mass,
        "logp": logp(mol),
        "donors": mol.hydrogen_bond_donors,
        "acceptors": mol.hydrogen_bond_acceptors,
        "rotatable": mol.rotatable_bonds,
        "rings": mol.rings,
        "lipinski_broken": broken,
        "veber_broken": sum(1 for ok in veber(mol).values() if not ok),
        "failed": [rule for rule, ok in checks.items() if not ok],
    }
    if potency_nm:
        out["efficiency"] = ligand_efficiency(mol, potency_nm)
    return out
