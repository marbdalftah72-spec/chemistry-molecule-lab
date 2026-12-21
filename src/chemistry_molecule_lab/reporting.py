"""Text, Markdown, and CSV reporting for formulas and inventory."""

from __future__ import annotations

import csv
import io

from .formula import composition
from .inventory import Inventory
from .reactions import Reaction
from .validation import require_non_empty_iterable


def formula_report_text(formula: str) -> str:
    data = composition(formula)
    lines = [
        f"Formula: {data['formula']}  (Hill: {data['hill_formula']}, "
        f"empirical: {data['empirical_formula']})",
        f"Molar mass: {data['molar_mass_g_per_mol']:.3f} g/mol",
        f"Total atoms: {data['total_atoms']}",
        "Composition:",
    ]
    for symbol, info in data["elements"].items():
        lines.append(
            f"  {symbol:<3} {info['name']:<16} count={info['count']:<3} "
            f"mass%={info['mass_percent']:.2f}")
    return "\n".join(lines)


def formulas_markdown(formulas) -> str:
    items = require_non_empty_iterable(formulas, "formulas")
    lines = [
        "| Formula | Hill | Empirical | Molar mass (g/mol) | Atoms |",
        "|---|---|---|---:|---:|",
    ]
    for formula in items:
        data = composition(formula)
        lines.append(
            f"| {data['formula']} | {data['hill_formula']} | "
            f"{data['empirical_formula']} | {data['molar_mass_g_per_mol']:.3f} | "
            f"{data['total_atoms']} |")
    return "\n".join(lines) + "\n"


def formulas_csv(formulas) -> str:
    items = require_non_empty_iterable(formulas, "formulas")
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["formula", "hill_formula", "empirical_formula",
                     "molar_mass_g_per_mol", "total_atoms"])
    for formula in items:
        data = composition(formula)
        writer.writerow([data["formula"], data["hill_formula"],
                         data["empirical_formula"],
                         f"{data['molar_mass_g_per_mol']:.4f}", data["total_atoms"]])
    return buffer.getvalue()


def reaction_report_text(reaction: Reaction) -> str:
    status = "balanced" if reaction.is_balanced() else f"NOT balanced, imbalance={reaction.imbalance()}"
    return "\n".join([
        f"Reaction: {reaction.original}",
        f"Status: {status}",
        f"Reactant atoms: {reaction.reactant_atoms()}",
        f"Product atoms: {reaction.product_atoms()}",
    ])


def inventory_markdown(inventory: Inventory) -> str:
    lines = [
        "| Item | Formula | Quantity (g) | Location | Low | Expired |",
        "|---|---|---:|---|---|---|",
    ]
    for item in inventory.items():
        lines.append(
            f"| {item.name} | {item.formula} | {item.quantity_g:.1f} | "
            f"{item.location} | {'yes' if item.is_low else 'no'} | "
            f"{'yes' if item.is_expired() else 'no'} |")
    summary = inventory.summary()
    lines.append("")
    lines.append(f"Items: {summary['item_count']}  "
                 f"Total mass: {summary['total_mass_g']:.1f} g  "
                 f"Low stock: {', '.join(summary['low_stock']) or 'none'}")
    return "\n".join(lines) + "\n"


def full_report(formulas, inventory: Inventory | None = None,
                title: str = "Chemistry Molecule Lab report") -> str:
    parts = [f"# {title}", "", "## Compounds", "", formulas_markdown(formulas)]
    if inventory is not None:
        parts += ["## Inventory", "", inventory_markdown(inventory)]
    return "\n".join(parts)
