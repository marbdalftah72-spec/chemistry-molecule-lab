"""Chemistry Molecule Lab: a standard-library-only chemistry platform."""

from .api import LabAPI
from .elements import ELEMENTS, Element, all_elements, get_element, search_elements
from .errors import (ChemistryError, FormulaParseError, InventoryError,
                     MoleculeError, PersistenceError, ReactionError,
                     UnknownElementError, UnknownOperationError, ValidationError)
from .formula import (atom_count, composition, degree_of_unsaturation,
                      empirical_formula, hill_formula, is_organic, mass_percent,
                      molar_mass, parse_formula)
from .inventory import Inventory, StockItem
from .molecule import Atom, Bond, Molecule, chain_molecule, parse_smiles_like
from .persistence import (Experiment, ExperimentLog, load_experiments,
                          load_inventory, save_experiments, save_inventory)
from .reactions import Reaction, Species, atom_economy, parse_reaction, percent_yield
from .safety import check_compatibility, screen
from .solutions import classify_ph, molarity, ph
from .stoichiometry import ideal_gas_moles, mass_from_moles, moles_from_mass

__version__ = "1.0.0"

__all__ = [
    "LabAPI", "ELEMENTS", "Element", "all_elements", "get_element",
    "search_elements", "ChemistryError", "FormulaParseError", "InventoryError",
    "MoleculeError", "PersistenceError", "ReactionError", "UnknownElementError",
    "UnknownOperationError", "ValidationError", "atom_count", "composition",
    "degree_of_unsaturation", "empirical_formula", "hill_formula", "is_organic",
    "mass_percent", "molar_mass", "parse_formula", "Inventory", "StockItem",
    "Atom", "Bond", "Molecule", "chain_molecule", "parse_smiles_like",
    "Experiment", "ExperimentLog", "load_experiments", "load_inventory",
    "save_experiments", "save_inventory", "Reaction", "Species", "atom_economy",
    "parse_reaction", "percent_yield", "check_compatibility", "screen",
    "classify_ph", "molarity", "ph", "ideal_gas_moles", "mass_from_moles",
    "moles_from_mass", "__version__",
]
