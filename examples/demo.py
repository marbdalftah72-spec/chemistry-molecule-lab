"""Runnable end-to-end example. Usage: PYTHONPATH=src python examples/demo.py"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from chemistry_molecule_lab import LabAPI, molar_mass, parse_reaction  # noqa: E402
from chemistry_molecule_lab.reporting import formulas_markdown  # noqa: E402


def main() -> None:
    print("Molar mass of glucose:", round(molar_mass("C6H12O6"), 3), "g/mol")
    reaction = parse_reaction("CH4 + 2O2 -> CO2 + 2H2O")
    print("Combustion balanced:", reaction.is_balanced())
    print(reaction.limiting_reagent({"CH4": 1.0, "O2": 1.0})["limiting_reagent"],
          "is limiting when both start at 1 mol")
    print()
    print(formulas_markdown(["H2O", "CO2", "NaCl", "C6H12O6"]))
    api = LabAPI()
    print(api.call("photon", {"wavelength_nm": 530})["result"])


if __name__ == "__main__":
    main()
