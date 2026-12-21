import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from chemistry_molecule_lab import elements, formula  # noqa: E402
from chemistry_molecule_lab.errors import FormulaParseError, UnknownElementError  # noqa: E402


class TestElements(unittest.TestCase):
    def test_lookup_by_symbol(self):
        self.assertEqual(elements.get_element("Fe").name, "Iron")

    def test_lookup_by_name_case_insensitive(self):
        self.assertEqual(elements.get_element("iron").symbol, "Fe")

    def test_lookup_by_atomic_number(self):
        self.assertEqual(elements.get_element(8).symbol, "O")

    def test_unknown_element_raises(self):
        with self.assertRaises(UnknownElementError):
            elements.get_element("Xx")

    def test_search(self):
        symbols = [el.symbol for el in elements.search_elements("carb")]
        self.assertIn("C", symbols)

    def test_category_filter(self):
        halogens = {el.symbol for el in elements.elements_by_category("halogen")}
        self.assertTrue({"F", "Cl", "Br", "I"} <= halogens)

    def test_period_and_group(self):
        self.assertIn("Na", [el.symbol for el in elements.elements_by_period(3)])
        self.assertIn("K", [el.symbol for el in elements.elements_by_group(1)])

    def test_most_electronegative_is_fluorine(self):
        self.assertEqual(elements.most_electronegative().symbol, "F")

    def test_table_size(self):
        self.assertGreaterEqual(len(elements.all_elements()), 30)


class TestFormula(unittest.TestCase):
    def test_parse_water(self):
        self.assertEqual(formula.parse_formula("H2O"), {"H": 2, "O": 1})

    def test_parse_nested_group(self):
        self.assertEqual(formula.parse_formula("Ca(OH)2"), {"Ca": 1, "O": 2, "H": 2})

    def test_parse_complex_salt(self):
        self.assertEqual(formula.parse_formula("Al2(SO4)3"),
                         {"Al": 2, "S": 3, "O": 12})

    def test_parse_hydrate_dot(self):
        counts = formula.parse_formula("CuSO4.5H2O")
        self.assertEqual(counts, {"Cu": 1, "S": 1, "O": 9, "H": 10})

    def test_parse_brackets(self):
        self.assertEqual(formula.parse_formula("K4[Fe(CN)6]"),
                         {"K": 4, "Fe": 1, "C": 6, "N": 6})

    def test_parse_invalid(self):
        for bad in ["", "H2O)", "(H2O", "Xx2", "2", "H0"]:
            with self.assertRaises((FormulaParseError, Exception), msg=bad):
                formula.parse_formula(bad)

    def test_molar_mass_water(self):
        self.assertAlmostEqual(formula.molar_mass("H2O"), 18.015, places=3)

    def test_molar_mass_glucose(self):
        self.assertAlmostEqual(formula.molar_mass("C6H12O6"), 180.156, places=2)

    def test_mass_percent_sums_to_100(self):
        self.assertAlmostEqual(sum(formula.mass_percent("NaCl").values()), 100.0, places=6)

    def test_empirical_formula(self):
        self.assertEqual(formula.empirical_formula("C6H12O6"), "CH2O")
        self.assertEqual(formula.empirical_formula("H2O2"), "HO")

    def test_hill_formula(self):
        self.assertEqual(formula.hill_formula("O6H12C6"), "C6H12O6")
        self.assertEqual(formula.hill_formula("NaCl"), "ClNa")

    def test_atom_and_element_count(self):
        self.assertEqual(formula.atom_count("C6H12O6"), 24)
        self.assertEqual(formula.element_count("H2SO4", "O"), 4)
        self.assertTrue(formula.contains_element("H2SO4", "S"))
        self.assertFalse(formula.contains_element("H2SO4", "Na"))

    def test_is_organic_and_unsaturation(self):
        self.assertTrue(formula.is_organic("CH4"))
        self.assertFalse(formula.is_organic("NaCl"))
        self.assertEqual(formula.degree_of_unsaturation("C6H6"), 4)
        self.assertEqual(formula.degree_of_unsaturation("CH4"), 0)

    def test_composition_dict(self):
        data = formula.composition("CO2")
        self.assertEqual(data["total_atoms"], 3)
        self.assertAlmostEqual(data["molar_mass_g_per_mol"], 44.009, places=3)
        self.assertEqual(data["elements"]["O"]["count"], 2)


if __name__ == "__main__":
    unittest.main()
