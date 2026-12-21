"""Molecular graph model plus a small SMILES-like chain parser.

The parser covers a teaching subset: atom symbols (including two-letter
``Cl`` / ``Br``), branches in parentheses, and single / double / triple
bonds (``-``, ``=``, ``#``). Ring closures and aromatic lower-case atoms
are intentionally out of scope and raise a clear error.
"""

from __future__ import annotations

from collections import Counter, deque
from dataclasses import dataclass, field

from .elements import get_element
from .errors import MoleculeError
from .formula import hill_formula
from .validation import require_non_empty_string, require_positive_int

# Typical maximum bond-order sum used for valence warnings.
_TYPICAL_VALENCE = {"H": 1, "C": 4, "N": 3, "O": 2, "F": 1, "Cl": 1, "Br": 1,
                    "I": 1, "S": 6, "P": 5, "B": 3, "Si": 4}
_BOND_SYMBOLS = {"-": 1, "=": 2, "#": 3}
_BOND_NAMES = {1: "single", 2: "double", 3: "triple"}


@dataclass
class Atom:
    index: int
    symbol: str

    @property
    def element(self):
        return get_element(self.symbol)


@dataclass
class Bond:
    first: int
    second: int
    order: int = 1

    @property
    def name(self) -> str:
        return _BOND_NAMES[self.order]


@dataclass
class Molecule:
    name: str = "molecule"
    atoms: list[Atom] = field(default_factory=list)
    bonds: list[Bond] = field(default_factory=list)

    def add_atom(self, symbol: str) -> int:
        element = get_element(symbol)  # raises for unknown symbols
        atom = Atom(index=len(self.atoms), symbol=element.symbol)
        self.atoms.append(atom)
        return atom.index

    def add_bond(self, first: int, second: int, order: int = 1) -> Bond:
        for idx in (first, second):
            if not 0 <= idx < len(self.atoms):
                raise MoleculeError(f"atom index {idx} out of range")
        if first == second:
            raise MoleculeError("an atom cannot bond to itself")
        if order not in _BOND_NAMES:
            raise MoleculeError(f"bond order must be 1, 2, or 3, got {order}")
        if self.bond_between(first, second) is not None:
            raise MoleculeError(f"bond already exists between {first} and {second}")
        bond = Bond(first, second, order)
        self.bonds.append(bond)
        return bond

    def bond_between(self, first: int, second: int) -> Bond | None:
        for bond in self.bonds:
            if {bond.first, bond.second} == {first, second}:
                return bond
        return None

    def neighbours(self, index: int) -> list[int]:
        result = []
        for bond in self.bonds:
            if bond.first == index:
                result.append(bond.second)
            elif bond.second == index:
                result.append(bond.first)
        return sorted(result)

    def degree(self, index: int) -> int:
        return len(self.neighbours(index))

    def bond_order_sum(self, index: int) -> int:
        return sum(b.order for b in self.bonds if index in (b.first, b.second))

    def formula_counts(self) -> dict[str, int]:
        return dict(Counter(atom.symbol for atom in self.atoms))

    def hill_formula(self) -> str:
        counts = self.formula_counts()
        text = "".join(s + str(c) for s, c in counts.items())
        return hill_formula(text) if text else ""

    def molar_mass(self) -> float:
        return sum(atom.element.atomic_mass for atom in self.atoms)

    def connected_components(self) -> list[list[int]]:
        seen: set[int] = set()
        components = []
        for atom in self.atoms:
            if atom.index in seen:
                continue
            component, queue = [], deque([atom.index])
            seen.add(atom.index)
            while queue:
                current = queue.popleft()
                component.append(current)
                for nxt in self.neighbours(current):
                    if nxt not in seen:
                        seen.add(nxt)
                        queue.append(nxt)
            components.append(sorted(component))
        return components

    def is_connected(self) -> bool:
        return len(self.connected_components()) <= 1

    def ring_count(self) -> int:
        """Cyclomatic number: bonds - atoms + components."""
        if not self.atoms:
            return 0
        return len(self.bonds) - len(self.atoms) + len(self.connected_components())

    def valence_warnings(self) -> list[str]:
        warnings = []
        for atom in self.atoms:
            limit = _TYPICAL_VALENCE.get(atom.symbol)
            total = self.bond_order_sum(atom.index)
            if limit is not None and total > limit:
                warnings.append(
                    f"atom {atom.index} ({atom.symbol}) bond-order sum {total} "
                    f"exceeds typical valence {limit}")
        return warnings

    def implicit_hydrogens(self, index: int) -> int:
        """Hydrogens needed to fill typical valence (0 if unknown/full)."""
        symbol = self.atoms[index].symbol
        limit = _TYPICAL_VALENCE.get(symbol)
        if limit is None or symbol == "H":
            return 0
        return max(0, limit - self.bond_order_sum(index))

    def formula_with_implicit_hydrogens(self) -> str:
        counts = Counter(self.formula_counts())
        counts["H"] += sum(self.implicit_hydrogens(a.index) for a in self.atoms)
        if counts["H"] == 0:
            del counts["H"]
        text = "".join(s + str(c) for s, c in counts.items())
        return hill_formula(text) if text else ""

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "atoms": [{"index": a.index, "symbol": a.symbol} for a in self.atoms],
            "bonds": [{"first": b.first, "second": b.second, "order": b.order,
                       "name": b.name} for b in self.bonds],
            "hill_formula": self.hill_formula(),
            "formula_with_implicit_hydrogens": self.formula_with_implicit_hydrogens(),
            "molar_mass_g_per_mol": self.molar_mass(),
            "connected": self.is_connected(),
            "ring_count": self.ring_count(),
            "valence_warnings": self.valence_warnings(),
        }


def parse_smiles_like(text: str, name: str = "molecule") -> Molecule:
    """Parse the teaching SMILES subset described in the module docstring."""
    source = require_non_empty_string(text, "smiles")
    molecule = Molecule(name=name)
    stack: list[int] = []
    current: int | None = None
    pending_order = 1
    pos = 0
    while pos < len(source):
        char = source[pos]
        if char in _BOND_SYMBOLS:
            pending_order = _BOND_SYMBOLS[char]
            pos += 1
            continue
        if char == "(":
            if current is None:
                raise MoleculeError("branch before any atom")
            stack.append(current)
            pos += 1
            continue
        if char == ")":
            if not stack:
                raise MoleculeError("unmatched closing parenthesis")
            current = stack.pop()
            pending_order = 1
            pos += 1
            continue
        if char.isdigit():
            raise MoleculeError("ring-closure digits are not supported in this subset")
        if char.islower():
            raise MoleculeError("aromatic lower-case atoms are not supported in this subset")
        if not char.isupper():
            raise MoleculeError(f"unexpected character {char!r} at position {pos}")
        symbol = char
        if pos + 1 < len(source) and source[pos + 1].islower():
            symbol += source[pos + 1]
            pos += 1
        try:
            index = molecule.add_atom(symbol)
        except Exception as exc:
            raise MoleculeError(str(exc)) from exc
        if current is not None:
            molecule.add_bond(current, index, pending_order)
        current = index
        pending_order = 1
        pos += 1
    if stack:
        raise MoleculeError("unclosed branch parenthesis")
    if not molecule.atoms:
        raise MoleculeError("no atoms parsed")
    return molecule


def chain_molecule(symbol: str, length: int, name: str = "chain") -> Molecule:
    """Build a straight chain of ``length`` atoms of one element."""
    require_positive_int(length, "length")
    molecule = Molecule(name=name)
    previous = None
    for _ in range(length):
        index = molecule.add_atom(symbol)
        if previous is not None:
            molecule.add_bond(previous, index)
        previous = index
    return molecule
