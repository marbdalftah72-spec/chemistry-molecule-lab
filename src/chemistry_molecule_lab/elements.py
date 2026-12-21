"""Periodic-table data and queries.

Atomic masses are rounded standard values, suitable for education and
prototyping. Electronegativity uses the Pauling scale where commonly quoted;
``None`` means not applicable / not commonly quoted.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Optional

from .errors import UnknownElementError


@dataclass(frozen=True)
class Element:
    symbol: str
    name: str
    atomic_number: int
    atomic_mass: float  # g/mol
    group: Optional[int]
    period: int
    category: str
    electronegativity: Optional[float]
    valence_electrons: Optional[int]

    def to_dict(self) -> dict:
        return asdict(self)


# symbol, name, Z, mass, group, period, category, electronegativity, valence
_ROWS = [
    ("H", "Hydrogen", 1, 1.008, 1, 1, "nonmetal", 2.20, 1),
    ("He", "Helium", 2, 4.0026, 18, 1, "noble gas", None, 2),
    ("Li", "Lithium", 3, 6.94, 1, 2, "alkali metal", 0.98, 1),
    ("Be", "Beryllium", 4, 9.0122, 2, 2, "alkaline earth metal", 1.57, 2),
    ("B", "Boron", 5, 10.81, 13, 2, "metalloid", 2.04, 3),
    ("C", "Carbon", 6, 12.011, 14, 2, "nonmetal", 2.55, 4),
    ("N", "Nitrogen", 7, 14.007, 15, 2, "nonmetal", 3.04, 5),
    ("O", "Oxygen", 8, 15.999, 16, 2, "nonmetal", 3.44, 6),
    ("F", "Fluorine", 9, 18.998, 17, 2, "halogen", 3.98, 7),
    ("Ne", "Neon", 10, 20.180, 18, 2, "noble gas", None, 8),
    ("Na", "Sodium", 11, 22.990, 1, 3, "alkali metal", 0.93, 1),
    ("Mg", "Magnesium", 12, 24.305, 2, 3, "alkaline earth metal", 1.31, 2),
    ("Al", "Aluminium", 13, 26.982, 13, 3, "post-transition metal", 1.61, 3),
    ("Si", "Silicon", 14, 28.085, 14, 3, "metalloid", 1.90, 4),
    ("P", "Phosphorus", 15, 30.974, 15, 3, "nonmetal", 2.19, 5),
    ("S", "Sulfur", 16, 32.06, 16, 3, "nonmetal", 2.58, 6),
    ("Cl", "Chlorine", 17, 35.45, 17, 3, "halogen", 3.16, 7),
    ("Ar", "Argon", 18, 39.948, 18, 3, "noble gas", None, 8),
    ("K", "Potassium", 19, 39.098, 1, 4, "alkali metal", 0.82, 1),
    ("Ca", "Calcium", 20, 40.078, 2, 4, "alkaline earth metal", 1.00, 2),
    ("Cr", "Chromium", 24, 51.996, 6, 4, "transition metal", 1.66, None),
    ("Mn", "Manganese", 25, 54.938, 7, 4, "transition metal", 1.55, None),
    ("Fe", "Iron", 26, 55.845, 8, 4, "transition metal", 1.83, None),
    ("Co", "Cobalt", 27, 58.933, 9, 4, "transition metal", 1.88, None),
    ("Ni", "Nickel", 28, 58.693, 10, 4, "transition metal", 1.91, None),
    ("Cu", "Copper", 29, 63.546, 11, 4, "transition metal", 1.90, None),
    ("Zn", "Zinc", 30, 65.38, 12, 4, "transition metal", 1.65, None),
    ("Br", "Bromine", 35, 79.904, 17, 4, "halogen", 2.96, 7),
    ("Ag", "Silver", 47, 107.87, 11, 5, "transition metal", 1.93, None),
    ("Sn", "Tin", 50, 118.71, 14, 5, "post-transition metal", 1.96, 4),
    ("I", "Iodine", 53, 126.90, 17, 5, "halogen", 2.66, 7),
    ("Ba", "Barium", 56, 137.33, 2, 6, "alkaline earth metal", 0.89, 2),
    ("Au", "Gold", 79, 196.97, 11, 6, "transition metal", 2.54, None),
    ("Hg", "Mercury", 80, 200.59, 12, 6, "transition metal", 2.00, None),
    ("Pb", "Lead", 82, 207.2, 14, 6, "post-transition metal", 2.33, 4),
    ("U", "Uranium", 92, 238.03, None, 7, "actinide", 1.38, None),
]

ELEMENTS: dict[str, Element] = {row[0]: Element(*row) for row in _ROWS}
_BY_NAME = {el.name.lower(): el for el in ELEMENTS.values()}
_BY_NUMBER = {el.atomic_number: el for el in ELEMENTS.values()}


def get_element(identifier) -> Element:
    """Look up by symbol (``Fe``), name (``iron``), or atomic number (26)."""
    if isinstance(identifier, int) and not isinstance(identifier, bool):
        element = _BY_NUMBER.get(identifier)
        if element is None:
            raise UnknownElementError(f"no element with atomic number {identifier} in table")
        return element
    if isinstance(identifier, str):
        text = identifier.strip()
        if text in ELEMENTS:
            return ELEMENTS[text]
        titled = text[:1].upper() + text[1:2].lower() if len(text) <= 2 else text
        if titled in ELEMENTS:
            return ELEMENTS[titled]
        element = _BY_NAME.get(text.lower())
        if element is not None:
            return element
    raise UnknownElementError(f"unknown element: {identifier!r}")


def is_element(symbol: str) -> bool:
    return symbol in ELEMENTS


def all_elements() -> list[Element]:
    return sorted(ELEMENTS.values(), key=lambda el: el.atomic_number)


def elements_by_category(category: str) -> list[Element]:
    wanted = category.strip().lower()
    return [el for el in all_elements() if el.category.lower() == wanted]


def elements_by_period(period: int) -> list[Element]:
    return [el for el in all_elements() if el.period == period]


def elements_by_group(group: int) -> list[Element]:
    return [el for el in all_elements() if el.group == group]


def search_elements(query: str) -> list[Element]:
    """Substring search over symbol and name, case-insensitive."""
    needle = query.strip().lower()
    if not needle:
        return all_elements()
    return [el for el in all_elements()
            if needle in el.symbol.lower() or needle in el.name.lower()]


def categories() -> list[str]:
    return sorted({el.category for el in ELEMENTS.values()})


def most_electronegative() -> Element:
    candidates = [el for el in ELEMENTS.values() if el.electronegativity is not None]
    return max(candidates, key=lambda el: el.electronegativity)


def heaviest() -> Element:
    return max(ELEMENTS.values(), key=lambda el: el.atomic_mass)
