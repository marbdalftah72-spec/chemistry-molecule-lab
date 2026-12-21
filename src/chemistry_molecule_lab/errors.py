"""Exception hierarchy for Chemistry Molecule Lab."""


class ChemistryError(Exception):
    """Base class for all errors raised by this package."""


class ValidationError(ChemistryError, ValueError):
    """Raised when caller-supplied input fails validation."""


class UnknownElementError(ChemistryError, KeyError):
    """Raised when an element symbol or name is not in the table."""


class FormulaParseError(ChemistryError, ValueError):
    """Raised when a chemical formula cannot be parsed."""


class MoleculeError(ChemistryError, ValueError):
    """Raised for invalid molecular graph operations."""


class ReactionError(ChemistryError, ValueError):
    """Raised for malformed or unusable reaction equations."""


class InventoryError(ChemistryError, ValueError):
    """Raised for invalid inventory operations."""


class PersistenceError(ChemistryError, OSError):
    """Raised when saving or loading persisted data fails."""


class UnknownOperationError(ChemistryError, KeyError):
    """Raised when the API facade receives an unknown operation name."""
