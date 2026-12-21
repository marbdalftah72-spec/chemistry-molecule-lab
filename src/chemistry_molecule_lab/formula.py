"""Chemical formula parsing and composition analysis.

Supports nested groups with ``()``, ``[]``, ``{}``, leading coefficients,
and hydrates separated by ``·`` or ``.`` (for example ``CuSO4.5H2O``).
"""

from __future__ import annotations

import math
import re
from collections import Counter

from .elements import ELEMENTS, get_element
from .errors import FormulaParseError
from .validation import require_non_empty_string

_OPEN = {"(": ")", "[": "]", "{": "}"}
_CLOSE = set(_OPEN.values())
_HYDRATE_SPLIT = re.compile(r"[·.]")


def _parse_segment(text: str, pos: int, closing: str | None) -> tuple[Counter, int]:
    counts: Counter = Counter()
    length = len(text)
    while pos < length:
        char = text[pos]
        if closing is not None and char == closing:
            return counts, pos + 1
        if char in _CLOSE:
            raise FormulaParseError(f"unmatched closing bracket {char!r} at position {pos}")
        if char in _OPEN:
            inner, pos = _parse_segment(text, pos + 1, _OPEN[char])
            if not inner:
                raise FormulaParseError("empty bracket group in formula")
            multiplier, pos = _parse_number(text, pos)
            for symbol, count in inner.items():
                counts[symbol] += count * multiplier
            continue
        if char.isupper():
            symbol = char
            pos += 1
            if pos < length and text[pos].islower():
                symbol += text[pos]
                pos += 1
            if symbol not in ELEMENTS:
                raise FormulaParseError(f"unknown element symbol {symbol!r} in formula")
            count, pos = _parse_number(text, pos)
            counts[symbol] += count
            continue
        raise FormulaParseError(f"unexpected character {char!r} at position {pos}")
    if closing is not None:
        raise FormulaParseError(f"missing closing bracket {closing!r}")
    return counts, pos


def _parse_number(text: str, pos: int) -> tuple[int, int]:
    start = pos
    while pos < len(text) and text[pos].isdigit():
        pos += 1
    if pos == start:
        return 1, pos
    value = int(text[start:pos])
    if value <= 0:
        raise FormulaParseError("atom counts must be positive")
    return value, pos


def parse_formula(formula: str) -> dict[str, int]:
    """Parse a formula into an element -> atom-count mapping.

    >>> parse_formula("Ca(OH)2")
    {'Ca': 1, 'O': 2, 'H': 2}
    """
    text = require_non_empty_string(formula, "formula").replace(" ", "")
    total: Counter = Counter()
    for part in _HYDRATE_SPLIT.split(text):
        if not part:
            raise FormulaParseError(f"empty component in formula {formula!r}")
        coefficient, pos = _parse_number(part, 0)
        # A leading number is only a coefficient when a formula follows it;
        # _parse_number returns 1 with pos 0 when there is no digit.
        counts, end = _parse_segment(part, pos, None)
        if end != len(part) or not counts:
            raise FormulaParseError(f"could not parse formula component {part!r}")
        for symbol, count in counts.items():
            total[symbol] += count * coefficient
    return dict(total)


def molar_mass(formula: str) -> float:
    """Molar mass in g/mol."""
    return sum(get_element(symbol).atomic_mass * count
               for symbol, count in parse_formula(formula).items())


def atom_count(formula: str) -> int:
    return sum(parse_formula(formula).values())


def element_count(formula: str, symbol: str) -> int:
    return parse_formula(formula).get(get_element(symbol).symbol, 0)


def mass_percent(formula: str) -> dict[str, float]:
    """Mass percentage of each element; values sum to about 100."""
    counts = parse_formula(formula)
    total = sum(get_element(s).atomic_mass * c for s, c in counts.items())
    return {s: get_element(s).atomic_mass * c / total * 100.0
            for s, c in counts.items()}


def empirical_formula(formula: str) -> str:
    """Simplest whole-number ratio, Hill order (C, then H, then alphabetical)."""
    counts = parse_formula(formula)
    divisor = 0
    for count in counts.values():
        divisor = math.gcd(divisor, count)
    reduced = {s: c // divisor for s, c in counts.items()}
    return _hill_string(reduced)


def _hill_string(counts: dict[str, int]) -> str:
    if "C" in counts:
        order = ["C"] + (["H"] if "H" in counts else []) + \
            sorted(s for s in counts if s not in {"C", "H"})
    else:
        order = sorted(counts)
    return "".join(s + (str(counts[s]) if counts[s] != 1 else "") for s in order)


def hill_formula(formula: str) -> str:
    return _hill_string(parse_formula(formula))


def composition(formula: str) -> dict:
    """Full composition report as a plain dict (JSON-friendly)."""
    counts = parse_formula(formula)
    return {
        "formula": formula,
        "hill_formula": _hill_string(counts),
        "empirical_formula": empirical_formula(formula),
        "molar_mass_g_per_mol": molar_mass(formula),
        "total_atoms": sum(counts.values()),
        "elements": {
            symbol: {
                "count": count,
                "name": get_element(symbol).name,
                "atomic_mass": get_element(symbol).atomic_mass,
                "mass_percent": mass_percent(formula)[symbol],
            }
            for symbol, count in sorted(counts.items())
        },
    }


def contains_element(formula: str, symbol: str) -> bool:
    return element_count(formula, symbol) > 0


def is_organic(formula: str) -> bool:
    """Heuristic: contains both carbon and hydrogen."""
    counts = parse_formula(formula)
    return "C" in counts and "H" in counts


def degree_of_unsaturation(formula: str) -> float:
    """Index of hydrogen deficiency for C/H/N/X formulas.

    Halogens count as hydrogen; oxygen and sulfur are ignored.
    Returns a float so non-organic inputs are visible rather than hidden.
    """
    counts = parse_formula(formula)
    carbon = counts.get("C", 0)
    hydrogen = counts.get("H", 0) + sum(counts.get(x, 0) for x in ("F", "Cl", "Br", "I"))
    nitrogen = counts.get("N", 0)
    return carbon - hydrogen / 2 + nitrogen / 2 + 1
