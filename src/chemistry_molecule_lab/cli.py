"""Command-line interface: ``python -m chemistry_molecule_lab <command>``."""

from __future__ import annotations

import argparse
import json
import sys

from . import elements, solutions, stoichiometry
from .api import LabAPI
from .errors import ChemistryError
from .formula import composition
from .inventory import Inventory, StockItem
from .molecule import parse_smiles_like
from .reactions import parse_reaction
from .reporting import (formula_report_text, formulas_csv, formulas_markdown,
                        inventory_markdown, reaction_report_text)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="chemistry-molecule-lab",
        description="Chemistry Molecule Lab: formulas, molecules, reactions, "
                    "solutions, gases, inventory, and reports.")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("element", help="look up an element by symbol, name, or number")
    p.add_argument("identifier")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("elements", help="list/search elements")
    p.add_argument("query", nargs="?", default="")
    p.add_argument("--category")

    p = sub.add_parser("formula", help="analyse a chemical formula")
    p.add_argument("formula")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("molecule", help="parse a simple SMILES-like string, e.g. CCO")
    p.add_argument("smiles")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("reaction", help='check a reaction, e.g. "2H2 + O2 -> 2H2O"')
    p.add_argument("equation")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("ph", help="pH from hydrogen-ion concentration (mol/L)")
    p.add_argument("concentration", type=float)

    p = sub.add_parser("gas", help="ideal-gas moles from P (Pa), V (m3), T (K)")
    p.add_argument("--pressure", type=float, required=True)
    p.add_argument("--volume", type=float, required=True)
    p.add_argument("--temperature", type=float, required=True)
    p.add_argument("--formula", help="also report the mass of this gas")

    p = sub.add_parser("molarity", help="molarity from formula, mass (g), volume (L)")
    p.add_argument("formula")
    p.add_argument("--mass", type=float, required=True)
    p.add_argument("--volume", type=float, required=True)

    p = sub.add_parser("report", help="Markdown or CSV report for formulas")
    p.add_argument("formulas", nargs="+")
    p.add_argument("--format", choices=["markdown", "csv"], default="markdown")

    p = sub.add_parser("api", help="call the API-like facade with JSON params")
    p.add_argument("operation")
    p.add_argument("params_json", nargs="?", default="{}")

    sub.add_parser("demo", help="run a small end-to-end demonstration")
    return parser


def _demo() -> str:
    inventory = Inventory([
        StockItem("Sodium chloride", "NaCl", 500, location="shelf A"),
        StockItem("Copper sulfate", "CuSO4", 40, location="shelf B",
                  hazard_tags=["irritant", "environmental"]),
        StockItem("Glucose", "C6H12O6", 250, location="shelf A"),
    ])
    parts = [
        formula_report_text("C6H12O6"),
        "",
        reaction_report_text(parse_reaction("CH4 + 2O2 -> CO2 + 2H2O")),
        "",
        f"Ethanol (CCO) with implicit hydrogens: "
        f"{parse_smiles_like('CCO').formula_with_implicit_hydrogens()}",
        f"pH of 0.001 mol/L H+: {solutions.ph(0.001):.2f} "
        f"({solutions.classify_ph(solutions.ph(0.001))})",
        "",
        inventory_markdown(inventory),
    ]
    return "\n".join(parts)


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "element":
            identifier = int(args.identifier) if args.identifier.isdigit() else args.identifier
            element = elements.get_element(identifier)
            if args.json:
                print(json.dumps(element.to_dict(), indent=2))
            else:
                print(f"{element.symbol} - {element.name} (Z={element.atomic_number})")
                print(f"Atomic mass: {element.atomic_mass} g/mol")
                print(f"Category: {element.category}, period {element.period}, "
                      f"group {element.group}")
                print(f"Electronegativity: {element.electronegativity}")
        elif args.command == "elements":
            found = (elements.elements_by_category(args.category) if args.category
                     else elements.search_elements(args.query))
            for el in found:
                print(f"{el.atomic_number:>3} {el.symbol:<3} {el.name:<16} "
                      f"{el.atomic_mass:>9} g/mol  {el.category}")
            print(f"{len(found)} element(s)")
        elif args.command == "formula":
            if args.json:
                print(json.dumps(composition(args.formula), indent=2))
            else:
                print(formula_report_text(args.formula))
        elif args.command == "molecule":
            molecule = parse_smiles_like(args.smiles)
            if args.json:
                print(json.dumps(molecule.to_dict(), indent=2))
            else:
                print(f"Atoms: {len(molecule.atoms)}, bonds: {len(molecule.bonds)}")
                print(f"Formula (explicit atoms): {molecule.hill_formula()}")
                print(f"Formula (implicit H): {molecule.formula_with_implicit_hydrogens()}")
                warnings = molecule.valence_warnings()
                print(f"Valence warnings: {warnings or 'none'}")
        elif args.command == "reaction":
            reaction = parse_reaction(args.equation)
            if args.json:
                print(json.dumps(reaction.to_dict(), indent=2))
            else:
                print(reaction_report_text(reaction))
        elif args.command == "ph":
            value = solutions.ph(args.concentration)
            print(f"pH = {value:.3f} ({solutions.classify_ph(value)})")
        elif args.command == "gas":
            moles = stoichiometry.ideal_gas_moles(args.pressure, args.volume,
                                                  args.temperature)
            print(f"moles = {moles:.6f} mol")
            if args.formula:
                print(f"mass of {args.formula} = "
                      f"{stoichiometry.mass_from_moles(args.formula, moles):.3f} g")
        elif args.command == "molarity":
            value = solutions.molarity(args.formula, args.mass, args.volume)
            print(f"molarity = {value:.6f} mol/L")
        elif args.command == "report":
            print(formulas_csv(args.formulas) if args.format == "csv"
                  else formulas_markdown(args.formulas), end="")
        elif args.command == "api":
            try:
                params = json.loads(args.params_json)
            except json.JSONDecodeError as exc:
                print(f"error: params must be valid JSON ({exc})", file=sys.stderr)
                return 2
            print(json.dumps(LabAPI().call(args.operation, params), indent=2))
        elif args.command == "demo":
            print(_demo())
    except (ChemistryError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
