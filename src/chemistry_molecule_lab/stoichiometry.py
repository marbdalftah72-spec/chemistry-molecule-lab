"""Stoichiometry: moles, particles, ideal gas, and solution dilution."""

from __future__ import annotations

from .formula import molar_mass
from .validation import require_non_negative, require_positive

AVOGADRO = 6.02214076e23  # particles per mole, exact by SI definition
GAS_CONSTANT = 8.314462618  # J/(mol*K)


def moles_from_mass(formula: str, mass_g) -> float:
    return require_positive(mass_g, "mass_g") / molar_mass(formula)


def mass_from_moles(formula: str, moles) -> float:
    return require_non_negative(moles, "moles") * molar_mass(formula)


def particles_from_moles(moles) -> float:
    return require_non_negative(moles, "moles") * AVOGADRO


def moles_from_particles(particles) -> float:
    return require_non_negative(particles, "particles") / AVOGADRO


def mass_of_particles(formula: str, particles) -> float:
    return mass_from_moles(formula, moles_from_particles(particles))


def ideal_gas_moles(pressure_pa, volume_m3, temperature_k) -> float:
    """n = PV / RT with SI units."""
    p = require_positive(pressure_pa, "pressure_pa")
    v = require_positive(volume_m3, "volume_m3")
    t = require_positive(temperature_k, "temperature_k")
    return p * v / (GAS_CONSTANT * t)


def ideal_gas_pressure(moles, volume_m3, temperature_k) -> float:
    n = require_positive(moles, "moles")
    v = require_positive(volume_m3, "volume_m3")
    t = require_positive(temperature_k, "temperature_k")
    return n * GAS_CONSTANT * t / v


def ideal_gas_volume(moles, pressure_pa, temperature_k) -> float:
    n = require_positive(moles, "moles")
    p = require_positive(pressure_pa, "pressure_pa")
    t = require_positive(temperature_k, "temperature_k")
    return n * GAS_CONSTANT * t / p


def ideal_gas_temperature(moles, pressure_pa, volume_m3) -> float:
    n = require_positive(moles, "moles")
    p = require_positive(pressure_pa, "pressure_pa")
    v = require_positive(volume_m3, "volume_m3")
    return p * v / (n * GAS_CONSTANT)


def gas_density(formula: str, pressure_pa, temperature_k) -> float:
    """Density of an ideal gas in g/L."""
    p = require_positive(pressure_pa, "pressure_pa")
    t = require_positive(temperature_k, "temperature_k")
    return p * molar_mass(formula) / (GAS_CONSTANT * t) / 1000.0


def dilution_final_concentration(c1, v1, v2) -> float:
    """C2 from C1*V1 = C2*V2 (any consistent concentration/volume units)."""
    return (require_positive(c1, "c1") * require_positive(v1, "v1")
            / require_positive(v2, "v2"))


def dilution_final_volume(c1, v1, c2) -> float:
    return (require_positive(c1, "c1") * require_positive(v1, "v1")
            / require_positive(c2, "c2"))


def dilution_initial_volume(c1, c2, v2) -> float:
    return (require_positive(c2, "c2") * require_positive(v2, "v2")
            / require_positive(c1, "c1"))


def mole_fraction(component_moles, total_moles) -> float:
    component = require_non_negative(component_moles, "component_moles")
    total = require_positive(total_moles, "total_moles")
    if component > total:
        from .errors import ValidationError
        raise ValidationError("component moles cannot exceed total moles")
    return component / total


def parts_per_million(solute_mass_g, solution_mass_g) -> float:
    solute = require_non_negative(solute_mass_g, "solute_mass_g")
    solution = require_positive(solution_mass_g, "solution_mass_g")
    return solute / solution * 1_000_000.0
