import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from chemistry_molecule_lab import molecule, reactions  # noqa: E402
from chemistry_molecule_lab.errors import MoleculeError, ReactionError  # noqa: E402


class TestMolecule(unittest.TestCase):
    def test_parse_ethanol_chain(self):
        mol = molecule.parse_smiles_like("CCO")
        self.assertEqual(len(mol.atoms), 3)
        self.assertEqual(len(mol.bonds), 2)
        self.assertEqual(mol.formula_with_implicit_hydrogens(), "C2H6O")

    def test_parse_branch_and_double_bond(self):
        mol = molecule.parse_smiles_like("CC(=O)O")
        self.assertEqual(mol.formula_with_implicit_hydrogens(), "C2H4O2")
        orders = sorted(b.order for b in mol.bonds)
        self.assertEqual(orders, [1, 1, 2])

    def test_two_letter_atoms(self):
        mol = molecule.parse_smiles_like("CCl")
        self.assertEqual(mol.formula_counts(), {"C": 1, "Cl": 1})

    def test_invalid_smiles(self):
        for bad in ["", "c1ccccc1", "CC(", "C)", "CXx"]:
            with self.assertRaises((MoleculeError, Exception), msg=bad):
                molecule.parse_smiles_like(bad)

    def test_degrees_and_neighbours(self):
        mol = molecule.parse_smiles_like("CCO")
        self.assertEqual(mol.degree(1), 2)
        self.assertEqual(mol.neighbours(1), [0, 2])

    def test_connected_and_rings(self):
        mol = molecule.Molecule()
        a, b, c = mol.add_atom("C"), mol.add_atom("C"), mol.add_atom("C")
        mol.add_bond(a, b)
        mol.add_bond(b, c)
        mol.add_bond(c, a)
        self.assertTrue(mol.is_connected())
        self.assertEqual(mol.ring_count(), 1)

    def test_disconnected_components(self):
        mol = molecule.Molecule()
        mol.add_atom("Na")
        mol.add_atom("Cl")
        self.assertFalse(mol.is_connected())
        self.assertEqual(len(mol.connected_components()), 2)

    def test_valence_warning(self):
        mol = molecule.Molecule()
        carbon = mol.add_atom("C")
        for _ in range(5):
            mol.add_bond(carbon, mol.add_atom("H"))
        self.assertEqual(len(mol.valence_warnings()), 1)

    def test_duplicate_bond_rejected(self):
        mol = molecule.chain_molecule("C", 2)
        with self.assertRaises(MoleculeError):
            mol.add_bond(0, 1)

    def test_chain_molecule(self):
        mol = molecule.chain_molecule("C", 4)
        self.assertEqual(len(mol.atoms), 4)
        self.assertEqual(mol.ring_count(), 0)


class TestReactions(unittest.TestCase):
    def test_balanced_reaction(self):
        reaction = reactions.parse_reaction("2H2 + O2 -> 2H2O")
        self.assertTrue(reaction.is_balanced())
        self.assertEqual(reaction.imbalance(), {})

    def test_unbalanced_reaction(self):
        reaction = reactions.parse_reaction("H2 + O2 -> H2O")
        self.assertFalse(reaction.is_balanced())
        self.assertEqual(reaction.imbalance(), {"O": 1})

    def test_combustion_balanced(self):
        self.assertTrue(reactions.parse_reaction("CH4 + 2O2 -> CO2 + 2H2O").is_balanced())

    def test_arrow_variants(self):
        self.assertTrue(reactions.parse_reaction("2H2 + O2 = 2H2O").is_balanced())

    def test_missing_arrow_raises(self):
        with self.assertRaises(ReactionError):
            reactions.parse_reaction("H2 + O2")

    def test_limiting_reagent(self):
        reaction = reactions.parse_reaction("2H2 + O2 -> 2H2O")
        result = reaction.limiting_reagent({"H2": 4.0, "O2": 1.0})
        self.assertEqual(result["limiting_reagent"], "O2")
        self.assertAlmostEqual(result["leftover_mol"]["H2"], 2.0)
        self.assertAlmostEqual(result["products_mol"]["H2O"], 2.0)
        self.assertAlmostEqual(result["products_g"]["H2O"], 36.03, places=2)

    def test_theoretical_and_percent_yield(self):
        reaction = reactions.parse_reaction("2H2 + O2 -> 2H2O")
        theoretical = reaction.theoretical_yield_g({"H2": 2.0, "O2": 1.0}, "H2O")
        self.assertAlmostEqual(reactions.percent_yield(theoretical / 2, theoretical), 50.0)

    def test_atom_economy(self):
        reaction = reactions.parse_reaction("CH4 + 2O2 -> CO2 + 2H2O")
        self.assertAlmostEqual(reactions.atom_economy(reaction, "CO2"), 55.0, delta=0.2)

    def test_reaction_to_dict(self):
        data = reactions.parse_reaction("2H2 + O2 -> 2H2O").to_dict()
        self.assertTrue(data["balanced"])
        self.assertEqual(data["reactant_atoms"], {"H": 4, "O": 2})


if __name__ == "__main__":
    unittest.main()
