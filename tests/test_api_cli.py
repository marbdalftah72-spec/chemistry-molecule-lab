import contextlib
import io
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from chemistry_molecule_lab import LabAPI, cli  # noqa: E402
from chemistry_molecule_lab.errors import UnknownOperationError, ValidationError  # noqa: E402


def run_cli(argv):
    stdout, stderr = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        code = cli.main(argv)
    return code, stdout.getvalue(), stderr.getvalue()


class TestAPI(unittest.TestCase):
    def setUp(self):
        self.api = LabAPI()

    def test_operations_listed(self):
        operations = self.api.operations()
        for expected in ["formula", "reaction", "ph", "gas", "inventory_summary"]:
            self.assertIn(expected, operations)

    def test_formula_operation(self):
        result = self.api.call("formula", {"formula": "H2O"})["result"]
        self.assertAlmostEqual(result["molar_mass_g_per_mol"], 18.015, places=3)

    def test_element_and_elements_operations(self):
        self.assertEqual(self.api.call("element", {"identifier": "Fe"})["result"]["name"], "Iron")
        halogens = self.api.call("elements", {"category": "halogen"})["result"]
        self.assertGreaterEqual(halogens["count"], 4)

    def test_reaction_with_limiting(self):
        result = self.api.call("reaction", {
            "equation": "2H2 + O2 -> 2H2O",
            "moles": {"H2": 4.0, "O2": 1.0},
        })["result"]
        self.assertTrue(result["balanced"])
        self.assertEqual(result["limiting"]["limiting_reagent"], "O2")

    def test_ph_gas_molarity_dilution(self):
        self.assertAlmostEqual(
            self.api.call("ph", {"hydrogen_concentration": 1e-7})["result"]["ph"], 7.0)
        gas = self.api.call("gas", {"pressure_pa": 101325, "volume_m3": 0.024465,
                                    "temperature_k": 298.15, "formula": "O2"})["result"]
        self.assertAlmostEqual(gas["moles"], 1.0, places=2)
        self.assertIn("mass_g", gas)
        self.assertAlmostEqual(
            self.api.call("dilution", {"c1": 2, "v1": 50, "v2": 500})
            ["result"]["final_concentration"], 0.2)

    def test_gibbs_photon_convert_safety(self):
        gibbs = self.api.call("gibbs", {"delta_h_kj": -100, "delta_s_j_per_k": -100,
                                        "temperature_k": 298})["result"]
        self.assertTrue(gibbs["spontaneous"])
        photon = self.api.call("photon", {"wavelength_nm": 500})["result"]
        self.assertEqual(photon["region"], "visible")
        converted = self.api.call("convert", {"kind": "mass", "value": 1,
                                              "source": "kg", "target": "g"})["result"]
        self.assertEqual(converted["value"], 1000.0)
        self.assertEqual(self.api.call("safety", {"tags": ["toxic"]})["result"]["risk_level"],
                         "severe")

    def test_molecule_and_report_operations(self):
        molecule = self.api.call("molecule", {"smiles": "CCO"})["result"]
        self.assertEqual(molecule["formula_with_implicit_hydrogens"], "C2H6O")
        report = self.api.call("report", {"formulas": ["H2O"], "format": "csv"})["result"]
        self.assertIn("H2O", report["content"])

    def test_inventory_operations_are_stateful(self):
        self.api.call("inventory_add", {"name": "Salt", "formula": "NaCl",
                                        "quantity_g": 100})
        summary = self.api.call("inventory_summary")["result"]
        self.assertEqual(summary["item_count"], 1)

    def test_unknown_operation_and_missing_param(self):
        with self.assertRaises(UnknownOperationError):
            self.api.call("teleport")
        with self.assertRaises(ValidationError):
            self.api.call("formula", {})


class TestCLI(unittest.TestCase):
    def test_element_command(self):
        code, out, _ = run_cli(["element", "Fe"])
        self.assertEqual(code, 0)
        self.assertIn("Iron", out)

    def test_formula_json_command(self):
        code, out, _ = run_cli(["formula", "Ca(OH)2", "--json"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["total_atoms"], 5)

    def test_reaction_command(self):
        code, out, _ = run_cli(["reaction", "2H2 + O2 -> 2H2O"])
        self.assertEqual(code, 0)
        self.assertIn("balanced", out)

    def test_ph_and_gas_commands(self):
        code, out, _ = run_cli(["ph", "0.001"])
        self.assertEqual(code, 0)
        self.assertIn("3.000", out)
        code, out, _ = run_cli(["gas", "--pressure", "101325", "--volume", "0.024",
                                "--temperature", "298", "--formula", "O2"])
        self.assertEqual(code, 0)
        self.assertIn("moles", out)

    def test_molecule_and_report_commands(self):
        code, out, _ = run_cli(["molecule", "CCO"])
        self.assertEqual(code, 0)
        self.assertIn("C2H6O", out)
        code, out, _ = run_cli(["report", "H2O", "CO2", "--format", "csv"])
        self.assertEqual(code, 0)
        self.assertIn("CO2", out)

    def test_api_and_demo_commands(self):
        code, out, _ = run_cli(["api", "formula", '{"formula": "H2O"}'])
        self.assertEqual(code, 0)
        self.assertIn("molar_mass", out)
        code, out, _ = run_cli(["demo"])
        self.assertEqual(code, 0)
        self.assertIn("Glucose", out)

    def test_invalid_formula_returns_error_code(self):
        code, _, err = run_cli(["formula", "Xx9"])
        self.assertEqual(code, 1)
        self.assertIn("error", err)


if __name__ == "__main__":
    unittest.main()
