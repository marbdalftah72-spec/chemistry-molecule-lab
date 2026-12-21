import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from chemistry_molecule_lab import persistence, reporting, safety  # noqa: E402
from chemistry_molecule_lab.errors import InventoryError, PersistenceError  # noqa: E402
from chemistry_molecule_lab.inventory import Inventory, StockItem  # noqa: E402


def sample_inventory():
    return Inventory([
        StockItem("Sodium chloride", "NaCl", 500, location="shelf A"),
        StockItem("Copper sulfate", "CuSO4", 40, location="shelf B",
                  hazard_tags=["irritant"], expiry="2000-01-01"),
    ])


class TestInventory(unittest.TestCase):
    def test_add_get_contains(self):
        inventory = sample_inventory()
        self.assertEqual(len(inventory), 2)
        self.assertIn("sodium chloride", inventory)
        self.assertEqual(inventory.get("Sodium Chloride").formula, "NaCl")

    def test_duplicate_add_rejected(self):
        inventory = sample_inventory()
        with self.assertRaises(InventoryError):
            inventory.add(StockItem("Sodium chloride", "NaCl", 10))

    def test_restock_and_consume(self):
        inventory = sample_inventory()
        inventory.restock("Copper sulfate", 100)
        self.assertEqual(inventory.get("Copper sulfate").quantity_g, 140)
        inventory.consume("Copper sulfate", 40)
        self.assertEqual(inventory.get("Copper sulfate").quantity_g, 100)

    def test_consume_too_much_rejected(self):
        inventory = sample_inventory()
        with self.assertRaises(InventoryError):
            inventory.consume("Sodium chloride", 9999)

    def test_low_stock_and_expired(self):
        inventory = sample_inventory()
        self.assertEqual([i.name for i in inventory.low_stock()], ["Copper sulfate"])
        expired = inventory.expired(on=date(2026, 1, 1))
        self.assertEqual([i.name for i in expired], ["Copper sulfate"])

    def test_search_and_summary(self):
        inventory = sample_inventory()
        self.assertEqual(len(inventory.search("shelf a")), 1)
        summary = inventory.summary()
        self.assertEqual(summary["item_count"], 2)
        self.assertAlmostEqual(summary["total_mass_g"], 540.0)

    def test_invalid_item_rejected(self):
        with self.assertRaises(Exception):
            StockItem("Bad", "Xx9", 10)
        with self.assertRaises(Exception):
            StockItem("Bad", "NaCl", -5)


class TestSafety(unittest.TestCase):
    def test_screen_levels(self):
        self.assertEqual(safety.screen([])["risk_level"], "minimal")
        self.assertEqual(safety.screen(["irritant"])["risk_level"], "low")
        self.assertEqual(safety.screen(["toxic"])["risk_level"], "severe")
        self.assertIn("disclaimer", safety.screen(["corrosive"]))

    def test_unknown_tag_rejected(self):
        with self.assertRaises(Exception):
            safety.screen(["spicy"])

    def test_compatibility(self):
        result = safety.check_compatibility(["flammable"], ["oxidizer"])
        self.assertFalse(result["compatible"])
        self.assertTrue(safety.check_compatibility(["irritant"], ["irritant"])["compatible"])


class TestPersistence(unittest.TestCase):
    def test_inventory_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "inventory.json"
            persistence.save_inventory(sample_inventory(), path)
            loaded = persistence.load_inventory(path)
            self.assertEqual(len(loaded), 2)
            self.assertEqual(loaded.get("Copper sulfate").hazard_tags, ["irritant"])

    def test_experiment_round_trip(self):
        log = persistence.ExperimentLog()
        experiment = persistence.Experiment(title="Titration", formulas=["HCl", "NaOH"])
        experiment.add_observation("Endpoint reached")
        experiment.record_result("molarity", 0.1)
        log.add(experiment)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "experiments.json"
            persistence.save_experiments(log, path)
            loaded = persistence.load_experiments(path)
            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded.find("titr")[0].results["molarity"], 0.1)

    def test_missing_file_raises(self):
        with self.assertRaises(PersistenceError):
            persistence.load_inventory("/nonexistent/definitely/missing.json")

    def test_wrong_kind_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "experiments.json"
            persistence.save_experiments(persistence.ExperimentLog(), path)
            with self.assertRaises(PersistenceError):
                persistence.load_inventory(path)


class TestReporting(unittest.TestCase):
    def test_formula_text(self):
        text = reporting.formula_report_text("H2O")
        self.assertIn("18.015", text)
        self.assertIn("Hydrogen", text)

    def test_markdown_and_csv(self):
        markdown = reporting.formulas_markdown(["H2O", "CO2"])
        self.assertIn("| H2O |", markdown)
        csv_text = reporting.formulas_csv(["H2O"])
        self.assertIn("formula,hill_formula", csv_text)
        self.assertIn("H2O", csv_text)

    def test_inventory_and_full_report(self):
        report = reporting.full_report(["NaCl"], inventory=sample_inventory())
        self.assertIn("## Compounds", report)
        self.assertIn("## Inventory", report)
        self.assertIn("Sodium chloride", report)


if __name__ == "__main__":
    unittest.main()
