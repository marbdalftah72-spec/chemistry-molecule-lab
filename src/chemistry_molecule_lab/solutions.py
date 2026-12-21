"""Solutions: concentration, pH, buffers, and titration."""

from __future__ import annotations

import math

from .formula import molar_mass
from .validation import require_non_negative, require_positive


def molarity(formula: str, mass_g, volume_l) -> float:
    """Moles of solute per litre of solution."""
    moles = require_positive(mass_g, "mass_g") / molar_mass(formula)
    return moles / require_positive(volume_l, "volume_l")


def molarity_from_moles(moles, volume_l) -> float:
    return require_non_negative(moles, "moles") / require_positive(volume_l, "volume_l")


def mass_for_molarity(formula: str, molarity_mol_l, volume_l) -> float:
    """Grams of solute needed for a target molarity and volume."""
    moles = require_positive(molarity_mol_l, "molarity") * require_positive(volume_l, "volume_l")
    return moles * molar_mass(formula)


def molality(formula: str, mass_g, solvent_kg) -> float:
    moles = require_positive(mass_g, "mass_g") / molar_mass(formula)
    return moles / require_positive(solvent_kg, "solvent_kg")


def mass_percent(solute_g, solution_g) -> float:
    solute = require_non_negative(solute_g, "solute_g")
    solution = require_positive(solution_g, "solution_g")
    if solute > solution:
        from .errors import ValidationError
        raise ValidationError("solute mass cannot exceed solution mass")
    return solute / solution * 100.0


def ph(hydrogen_concentration) -> float:
    """pH = -log10[H+], concentration in mol/L."""
    return -math.log10(require_positive(hydrogen_concentration, "hydrogen_concentration"))


def poh(hydroxide_concentration) -> float:
    return -math.log10(require_positive(hydroxide_concentration, "hydroxide_concentration"))


def hydrogen_concentration(ph_value) -> float:
    from .validation import require_number
    return 10.0 ** (-require_number(ph_value, "ph_value"))


def ph_from_poh(poh_value) -> float:
    from .validation import require_number
    return 14.0 - require_number(poh_value, "poh_value")


def classify_ph(ph_value) -> str:
    from .validation import require_number
    value = require_number(ph_value, "ph_value")
    if value < 6.5:
        return "acidic"
    if value > 7.5:
        return "basic"
    return "near neutral"


def weak_acid_ph(ka, concentration) -> float:
    """Approximate pH of a weak acid: [H+] = sqrt(Ka * C)."""
    h = math.sqrt(require_positive(ka, "ka") * require_positive(concentration, "concentration"))
    return -math.log10(h)


def buffer_ph(pka, base_concentration, acid_concentration) -> float:
    """Henderson-Hasselbalch equation."""
    from .validation import require_number
    ratio = (require_positive(base_concentration, "base_concentration")
             / require_positive(acid_concentration, "acid_concentration"))
    return require_number(pka, "pka") + math.log10(ratio)


def titration_unknown_molarity(known_molarity, known_volume_l,
                               unknown_volume_l, mole_ratio: float = 1.0) -> float:
    """M_unknown from M_known*V_known*ratio = M_unknown*V_unknown."""
    moles_known = (require_positive(known_molarity, "known_molarity")
                   * require_positive(known_volume_l, "known_volume_l"))
    return (moles_known * require_positive(mole_ratio, "mole_ratio")
            / require_positive(unknown_volume_l, "unknown_volume_l"))


def freezing_point_depression(kf, molality_value, van_t_hoff: float = 1.0) -> float:
    """Delta Tf = i * Kf * m, in degrees Celsius."""
    return (require_positive(van_t_hoff, "van_t_hoff")
            * require_positive(kf, "kf")
            * require_non_negative(molality_value, "molality"))


def osmotic_pressure(molarity_mol_l, temperature_k, van_t_hoff: float = 1.0) -> float:
    """Osmotic pressure in pascals: pi = i * M * R * T (M converted to mol/m3)."""
    from .stoichiometry import GAS_CONSTANT
    concentration = require_positive(molarity_mol_l, "molarity") * 1000.0
    return (require_positive(van_t_hoff, "van_t_hoff") * concentration
            * GAS_CONSTANT * require_positive(temperature_k, "temperature_k"))
