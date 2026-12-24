"""Runs the filters over a set of known molecules and prints the table."""
from screen import report, logp
from molecule import Molecule

# Real drugs and one deliberately awkward molecule, by their SMILES.
LIBRARY = [
    ("Aspirin",      "CC(=O)Oc1ccccc1C(=O)O", 20000),
    ("Paracetamol",  "CC(=O)Nc1ccc(O)cc1", None),
    ("Ibuprofen",    "CC(C)Cc1ccc(cc1)C(C)C(=O)O", 15000),
    ("Caffeine",     "Cn1cnc2c1c(=O)n(C)c(=O)n2C", None),
    ("Nifedipine",   "COC(=O)C1=C(C)NC(C)=C(C1c1ccccc1[N+](=O)[O-])C(=O)OC", None),
    ("Coumarin",     "O=c1ccc2ccccc2o1", None),
    ("Atorvastatin", "CC(C)c1c(C(=O)Nc2ccccc2)c(c3ccc(F)cc3)n(CCC(O)CC(O)CC(=O)O)c1c4ccccc4", 8),
    ("Cyclosporin-like", "CC(C)CC(NC(=O)C(C)NC(=O)C(CC(C)C)NC(=O)C(C)NC(=O)C(CC(C)C)N)"
                         "C(=O)NC(C)C(=O)NC(CC(C)C)C(=O)O", None),
]


def main():
    print(f"{'Molecule':<18}{'Formula':<16}{'Mass':>8}{'logP':>7}{'HBD':>5}{'HBA':>5}"
          f"{'Rot':>5}{'Ring':>5}  Rule of five")
    for name, smiles, potency in LIBRARY:
        r = report(name, smiles, potency)
        verdict = "passes" if r["lipinski_broken"] == 0 else \
            f"breaks {r['lipinski_broken']}: " + ", ".join(r["failed"])
        print(f"{r['name']:<18}{r['formula']:<16}{r['mass']:>8.1f}{r['logp']:>7.2f}"
              f"{r['donors']:>5}{r['acceptors']:>5}{r['rotatable']:>5}{r['rings']:>5}"
              f"  {verdict}")

    print("\nBinding per atom, where a potency is known")
    for name, smiles, potency in LIBRARY:
        if potency:
            r = report(name, smiles, potency)
            print(f"  {name:<16}{potency:>8} nM   {r['efficiency']:>6.3f} kJ per atom")
    print("  A small molecule binding moderately well is often the better starting")
    print("  point: there is room left to improve it.")

    print("\nWhat the rules are for")
    print("  They are guidelines from the drugs that worked, not laws. The last")
    print("  molecule in the table is a peptide, and it breaks almost everything:")
    print("  too heavy, too many donors, far too floppy. Peptides are real drugs,")
    print("  they are simply not swallowed as pills.")

    print("\nA note on the numbers")
    print("  The logP here is a simple sum over atoms. It gets the ranking roughly")
    print("  right and the exact value wrong: the published logP of aspirin is 1.19,")
    print(f"  this gives {logp(Molecule('CC(=O)Oc1ccccc1C(=O)O')):.2f}. Use it to compare,")
    print("  never to report.")


if __name__ == "__main__":
    main()
