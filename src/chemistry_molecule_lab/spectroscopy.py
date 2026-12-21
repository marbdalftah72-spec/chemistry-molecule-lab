"""Spectroscopy helpers: photons, Beer-Lambert law, and spectral regions."""

from __future__ import annotations

import math

from .validation import require_in_range, require_positive

SPEED_OF_LIGHT = 299_792_458.0  # m/s, exact
PLANCK = 6.62607015e-34  # J*s, exact
AVOGADRO = 6.02214076e23


def frequency_from_wavelength(wavelength_m) -> float:
    return SPEED_OF_LIGHT / require_positive(wavelength_m, "wavelength_m")


def wavelength_from_frequency(frequency_hz) -> float:
    return SPEED_OF_LIGHT / require_positive(frequency_hz, "frequency_hz")


def photon_energy_j(wavelength_m) -> float:
    """E = h c / lambda, joules per photon."""
    return PLANCK * SPEED_OF_LIGHT / require_positive(wavelength_m, "wavelength_m")


def photon_energy_ev(wavelength_m) -> float:
    return photon_energy_j(wavelength_m) / 1.602176634e-19


def molar_photon_energy_kj(wavelength_m) -> float:
    """Energy of one mole of photons, kJ/mol."""
    return photon_energy_j(wavelength_m) * AVOGADRO / 1000.0


def wavelength_nm_to_m(wavelength_nm) -> float:
    return require_positive(wavelength_nm, "wavelength_nm") * 1e-9


def spectral_region(wavelength_nm) -> str:
    """Coarse electromagnetic region for a wavelength in nanometres."""
    nm = require_positive(wavelength_nm, "wavelength_nm")
    if nm < 10:
        return "x-ray"
    if nm < 400:
        return "ultraviolet"
    if nm <= 700:
        return "visible"
    if nm <= 1_000_000:
        return "infrared"
    return "microwave or longer"


def visible_color(wavelength_nm) -> str:
    nm = require_in_range(wavelength_nm, "wavelength_nm", 380, 750)
    bands = [(450, "violet"), (495, "blue"), (570, "green"),
             (590, "yellow"), (620, "orange"), (751, "red")]
    for limit, color in bands:
        if nm < limit:
            return color
    return "red"


def absorbance(molar_absorptivity, path_length_cm, concentration_mol_l) -> float:
    """Beer-Lambert: A = epsilon * l * c."""
    return (require_positive(molar_absorptivity, "molar_absorptivity")
            * require_positive(path_length_cm, "path_length_cm")
            * require_positive(concentration_mol_l, "concentration"))


def concentration_from_absorbance(absorbance_value, molar_absorptivity,
                                  path_length_cm) -> float:
    return (require_positive(absorbance_value, "absorbance")
            / (require_positive(molar_absorptivity, "molar_absorptivity")
               * require_positive(path_length_cm, "path_length_cm")))


def transmittance(absorbance_value) -> float:
    """Fraction of light transmitted: T = 10^(-A)."""
    from .validation import require_non_negative
    return 10.0 ** (-require_non_negative(absorbance_value, "absorbance"))


def absorbance_from_transmittance(transmittance_fraction) -> float:
    fraction = require_in_range(transmittance_fraction, "transmittance", 1e-12, 1.0)
    return -math.log10(fraction)


def percent_transmittance(absorbance_value) -> float:
    return transmittance(absorbance_value) * 100.0
