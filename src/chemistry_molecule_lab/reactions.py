"""Reaction equation parsing, balance checking, and yield calculations."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass

from .errors import ReactionError
from .formula import molar_mass, parse_formula
from .validation import require_non_empty_string, require_positive

_ARROWS = ("->", "=>", "→", "=")
_TERM = re.compile(r"^\s*(\d+)?\s*([A-Za-z0-9()\[\]{}·.]+)\s*$")


@dataclass(frozen=True)
class Species:
    coefficient: int
    formula: str

    @property
    def molar_mass(self) -> float:
        return molar_mass(self.formula)

    def atom_counts(self) -> dict[str, int]:
        return {s: c * self.coefficient for s, c in parse_formula(self.formula).items()}


@dataclass(frozen=True)
class Reaction:
    reactants: tuple[Species, ...]
    products: tuple[Species, ...]
    original: str = ""

    def _totals(self, side: tuple[Species, ...]) -> Counter:
        total: Counter = Counter()
        for species in side:
            total.update(species.atom_counts())
        return total

    def reactant_atoms(self) -> dict[str, int]:
        return dict(self._totals(self.reactants))

    def product_atoms(self) -> dict[str, int]:
        return dict(self._totals(self.products))

    def is_balanced(self) -> bool:
        return self._totals(self.reactants) == self._totals(self.products)

    def imbalance(self) -> dict[str, int]:
        """Reactant minus product atom counts; empty dict when balanced."""
        left, right = self._totals(self.reactants), self._totals(self.products)
        diff = {}
        for symbol in sorted(set(left) | set(right)):
            delta = left.get(symbol, 0) - right.get(symbol, 0)
            if delta:
                diff[symbol] = delta
        return diff

    def reactant(self, formula: str) -> Species:
        for species in self.reactants:
            if species.formula == formula:
                return species
        raise ReactionError(f"{formula!r} is not a reactant in this reaction")

    def product(self, formula: str) -> Species:
        for species in self.products:
            if species.formula == formula:
                return species
        raise ReactionError(f"{formula!r} is not a product in this reaction")

    def limiting_reagent(self, moles: dict[str, float]) -> dict:
        """Given available moles per reactant formula, find the limiting one.

        Returns the limiting formula, reaction extent in moles, leftover
        moles per reactant, and moles of each product formed.
        """
        if not self.is_balanced():
            raise ReactionError("reaction must be balanced for limiting-reagent analysis")
        extents = {}
        for species in self.reactants:
            if species.formula not in moles:
                raise ReactionError(f"missing available moles for {species.formula!r}")
            available = moles[species.formula]
            if available < 0:
                raise ReactionError("available moles cannot be negative")
            extents[species.formula] = available / species.coefficient
        limiting = min(extents, key=extents.get)
        extent = extents[limiting]
        return {
            "limiting_reagent": limiting,
            "extent_mol": extent,
            "leftover_mol": {
                s.formula: moles[s.formula] - extent * s.coefficient
                for s in self.reactants
            },
            "products_mol": {s.formula: extent * s.coefficient for s in self.products},
            "products_g": {
                s.formula: extent * s.coefficient * s.molar_mass for s in self.products
            },
        }

    def theoretical_yield_g(self, moles: dict[str, float], product_formula: str) -> float:
        result = self.limiting_reagent(moles)
        self.product(product_formula)  # validates membership
        return result["products_g"][product_formula]

    def to_dict(self) -> dict:
        return {
            "equation": self.original,
            "reactants": [{"coefficient": s.coefficient, "formula": s.formula}
                          for s in self.reactants],
            "products": [{"coefficient": s.coefficient, "formula": s.formula}
                         for s in self.products],
            "balanced": self.is_balanced(),
            "imbalance": self.imbalance(),
            "reactant_atoms": self.reactant_atoms(),
            "product_atoms": self.product_atoms(),
        }


def _parse_side(text: str) -> tuple[Species, ...]:
    species = []
    for term in text.split("+"):
        match = _TERM.match(term)
        if not match or not match.group(2):
            raise ReactionError(f"could not parse reaction term {term.strip()!r}")
        coefficient = int(match.group(1)) if match.group(1) else 1
        if coefficient <= 0:
            raise ReactionError("coefficients must be positive")
        formula = match.group(2)
        parse_formula(formula)  # raises FormulaParseError for bad formulas
        species.append(Species(coefficient, formula))
    if not species:
        raise ReactionError("reaction side is empty")
    return tuple(species)


def parse_reaction(equation: str) -> Reaction:
    """Parse ``2H2 + O2 -> 2H2O`` (arrows: ``->``, ``=>``, ``→``, ``=``)."""
    text = require_non_empty_string(equation, "equation")
    for arrow in _ARROWS:
        if arrow in text:
            left, _, right = text.partition(arrow)
            if not left.strip() or not right.strip():
                raise ReactionError("reaction needs both reactants and products")
            return Reaction(_parse_side(left), _parse_side(right), original=text)
    raise ReactionError("reaction equation needs an arrow such as '->'")


def percent_yield(actual_g, theoretical_g) -> float:
    actual = require_positive(actual_g, "actual_g")
    theoretical = require_positive(theoretical_g, "theoretical_g")
    return actual / theoretical * 100.0


def atom_economy(reaction: Reaction, desired_product: str) -> float:
    """Mass of desired product over total reactant mass, as a percentage."""
    if not reaction.is_balanced():
        raise ReactionError("reaction must be balanced for atom economy")
    product = reaction.product(desired_product)
    reactant_mass = sum(s.coefficient * s.molar_mass for s in reaction.reactants)
    return product.coefficient * product.molar_mass / reactant_mass * 100.0
