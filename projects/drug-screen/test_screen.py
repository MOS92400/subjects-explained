import unittest
from molecule import Molecule
from screen import logp, lipinski, veber, ligand_efficiency, report


class Reading(unittest.TestCase):
    """Formulas and masses checked against the published values."""

    KNOWN = [
        ("CC(=O)Oc1ccccc1C(=O)O", "Aspirin", "C9H8O4", 180.16),
        ("CC(=O)Nc1ccc(O)cc1", "Paracetamol", "C8H9NO2", 151.16),
        ("CC(C)Cc1ccc(cc1)C(C)C(=O)O", "Ibuprofen", "C13H18O2", 206.28),
        ("Cn1cnc2c1c(=O)n(C)c(=O)n2C", "Caffeine", "C8H10N4O2", 194.19),
        ("O=c1ccc2ccccc2o1", "Coumarin", "C9H6O2", 146.14),
        ("CCO", "Ethanol", "C2H6O", 46.07),
        ("C", "Methane", "CH4", 16.04),
        ("c1ccccc1", "Benzene", "C6H6", 78.11),
        ("OC(=O)c1ccccc1O", "Salicylic acid", "C7H6O3", 138.12),
    ]

    def test_the_formula_matches_the_published_one(self):
        for smiles, name, formula, _ in self.KNOWN:
            with self.subTest(name):
                self.assertEqual(Molecule(smiles).formula, formula)

    def test_the_mass_matches_the_published_one(self):
        for smiles, name, _, mass in self.KNOWN:
            with self.subTest(name):
                self.assertAlmostEqual(Molecule(smiles).mass, mass, delta=0.05)

    def test_branches_and_rings_are_followed(self):
        self.assertEqual(Molecule("c1ccccc1").rings, 1)
        self.assertEqual(Molecule("C1CC1").rings, 1)
        self.assertEqual(Molecule("c1ccc2ccccc2c1").rings, 2)     # naphthalene
        self.assertEqual(Molecule("CCCC").rings, 0)

    def test_double_and_triple_bonds_change_the_hydrogens(self):
        self.assertEqual(Molecule("CC").formula, "C2H6")          # ethane
        self.assertEqual(Molecule("C=C").formula, "C2H4")         # ethene
        self.assertEqual(Molecule("C#C").formula, "C2H2")         # ethyne

    def test_a_charge_is_read(self):
        nitro = Molecule("C[N+](=O)[O-]")
        self.assertEqual(nitro.formula, "CH3NO2")

    def test_broken_strings_are_refused(self):
        for bad in ("", "CC(", "CC)", "C1CC", "CXC"):
            with self.subTest(bad), self.assertRaises(ValueError):
                Molecule(bad)


class Counting(unittest.TestCase):
    def test_donors_and_acceptors_of_aspirin(self):
        mol = Molecule("CC(=O)Oc1ccccc1C(=O)O")
        self.assertEqual(mol.hydrogen_bond_donors, 1)      # the acid OH
        self.assertEqual(mol.hydrogen_bond_acceptors, 4)   # four oxygens

    def test_caffeine_gives_no_hydrogen_bond(self):
        mol = Molecule("Cn1cnc2c1c(=O)n(C)c(=O)n2C")
        self.assertEqual(mol.hydrogen_bond_donors, 0)      # every N is capped

    def test_a_chain_has_more_rotatable_bonds_than_a_ring(self):
        chain = Molecule("CCCCCCCC")
        ring = Molecule("C1CCCCCCC1")
        self.assertGreater(chain.rotatable_bonds, ring.rotatable_bonds)

    def test_a_bond_inside_an_aromatic_ring_does_not_rotate(self):
        self.assertEqual(Molecule("c1ccccc1").rotatable_bonds, 0)

    def test_heavy_atoms_leave_out_the_hydrogens(self):
        self.assertEqual(Molecule("CCO").heavy_atoms, 3)


class Filters(unittest.TestCase):
    def test_aspirin_passes_every_rule(self):
        checks, broken = lipinski(Molecule("CC(=O)Oc1ccccc1C(=O)O"))
        self.assertEqual(broken, 0)
        self.assertTrue(all(checks.values()))

    def test_a_peptide_breaks_most_of_them(self):
        peptide = Molecule("CC(C)CC(NC(=O)C(C)NC(=O)C(CC(C)C)NC(=O)C(C)NC(=O)"
                           "C(CC(C)C)N)C(=O)NC(C)C(=O)NC(CC(C)C)C(=O)O")
        _, broken = lipinski(peptide)
        self.assertGreaterEqual(broken, 3)
        self.assertFalse(all(veber(peptide).values()))

    def test_logp_rises_with_a_longer_carbon_chain(self):
        short = logp(Molecule("CCO"))
        long = logp(Molecule("CCCCCCCCCCO"))
        self.assertGreater(long, short)

    def test_adding_oxygen_makes_it_prefer_water(self):
        self.assertGreater(logp(Molecule("CCCCCC")), logp(Molecule("OCC(O)C(O)CO")))

    def test_a_small_tight_binder_beats_a_big_one_per_atom(self):
        small = Molecule("CC(=O)Oc1ccccc1C(=O)O")
        big = Molecule("CC(C)c1c(C(=O)Nc2ccccc2)c(c3ccc(F)cc3)n(CCC(O)CC(O)CC(=O)O)"
                       "c1c4ccccc4")
        self.assertGreater(ligand_efficiency(small, 20000), ligand_efficiency(big, 8))

    def test_a_tighter_binder_of_the_same_size_scores_higher(self):
        mol = Molecule("CC(=O)Oc1ccccc1C(=O)O")
        self.assertGreater(ligand_efficiency(mol, 10), ligand_efficiency(mol, 10000))

    def test_an_impossible_potency_is_refused(self):
        with self.assertRaises(ValueError):
            ligand_efficiency(Molecule("CCO"), 0)

    def test_the_report_names_the_rules_that_were_broken(self):
        r = report("peptide", "CC(C)CC(NC(=O)C(C)NC(=O)C(CC(C)C)NC(=O)C(C)NC(=O)"
                              "C(CC(C)C)N)C(=O)NC(C)C(=O)NC(CC(C)C)C(=O)O")
        self.assertEqual(len(r["failed"]), r["lipinski_broken"])
        self.assertIn("mass under 500", r["failed"])


if __name__ == "__main__":
    unittest.main()
