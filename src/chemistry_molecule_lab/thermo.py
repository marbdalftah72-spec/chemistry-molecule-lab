"""Thermochemistry: enthalpy, Gibbs energy, equilibrium, and heat."""

from __future__ import annotations

import math

from .stoichiometry import GAS_CONSTANT
from .validation import (require_non_empty_iterable, require_non_negative,
                         require_number, require_positive)


def reaction_enthalpy(products: dict[str, float],
                      reactants: dict[str, float]) -> float:
    """Delta H = sum(products) - sum(reactants), kJ/mol.

    Each dict maps a label to coefficient * formation enthalpy already
    multiplied out by the caller, or simply label -> total contribution.
    """
    if not products or not reactants:
        from .errors import ValidationError
        raise ValidationError("products and reactants must both be non-empty")
    for label, value in list(products.items()) + list(reactants.items()):
        require_number(value, f"enthalpy[{label}]")
    return sum(products.values()) - sum(reactants.values())


def hess_sum(steps) -> float:
    """Sum enthalpy changes of Hess's-law steps (kJ/mol)."""
    values = require_non_empty_iterable(steps, "steps")
    return sum(require_number(v, "step") for v in values)


def gibbs_energy(delta_h_kj, delta_s_j_per_k, temperature_k) -> float:
    """Delta G = Delta H - T*Delta S, returned in kJ/mol."""
    h = require_number(delta_h_kj, "delta_h_kj")
    s = require_number(delta_s_j_per_k, "delta_s_j_per_k") / 1000.0
    t = require_positive(temperature_k, "temperature_k")
    return h - t * s


def is_spontaneous(delta_g_kj) -> bool:
    return require_number(delta_g_kj, "delta_g_kj") < 0


def equilibrium_constant(delta_g_kj, temperature_k) -> float:
    """K from Delta G = -RT ln K (Delta G in kJ/mol)."""
    g_joules = require_number(delta_g_kj, "delta_g_kj") * 1000.0
    t = require_positive(temperature_k, "temperature_k")
    return math.exp(-g_joules / (GAS_CONSTANT * t))


def delta_g_from_k(k_value, temperature_k) -> float:
    """Delta G in kJ/mol from equilibrium constant K."""
    k = require_positive(k_value, "k_value")
    t = require_positive(temperature_k, "temperature_k")
    return -GAS_CONSTANT * t * math.log(k) / 1000.0


def heat_required(mass_g, specific_heat_j_per_g_k, delta_t_k) -> float:
    """q = m * c * Delta T, in joules (sign follows Delta T)."""
    return (require_positive(mass_g, "mass_g")
            * require_positive(specific_heat_j_per_g_k, "specific_heat")
            * require_number(delta_t_k, "delta_t_k"))


def final_temperature(mass_g, specific_heat_j_per_g_k, heat_j, initial_t_k) -> float:
    m = require_positive(mass_g, "mass_g")
    c = require_positive(specific_heat_j_per_g_k, "specific_heat")
    return require_number(initial_t_k, "initial_t_k") + require_number(heat_j, "heat_j") / (m * c)


def calorimetry_heat(mass_water_g, delta_t_k,
                     specific_heat_j_per_g_k: float = 4.184) -> float:
    return heat_required(mass_water_g, specific_heat_j_per_g_k, delta_t_k)


def arrhenius_rate(pre_exponential, activation_energy_j, temperature_k) -> float:
    """k = A * exp(-Ea / RT)."""
    a = require_positive(pre_exponential, "pre_exponential")
    ea = require_non_negative(activation_energy_j, "activation_energy_j")
    t = require_positive(temperature_k, "temperature_k")
    return a * math.exp(-ea / (GAS_CONSTANT * t))


def half_life_first_order(rate_constant) -> float:
    """t_half = ln(2) / k, same time unit as 1/k."""
    return math.log(2) / require_positive(rate_constant, "rate_constant")


def first_order_remaining(initial, rate_constant, time) -> float:
    return (require_non_negative(initial, "initial")
            * math.exp(-require_positive(rate_constant, "rate_constant")
                       * require_non_negative(time, "time")))
