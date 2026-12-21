"""Unit conversions for mass, volume, temperature, pressure, and energy."""

from __future__ import annotations

from .errors import ValidationError
from .validation import require_number, require_positive

_MASS_TO_GRAMS = {"mg": 0.001, "g": 1.0, "kg": 1000.0, "t": 1_000_000.0, "lb": 453.59237, "oz": 28.349523125}
_VOLUME_TO_LITERS = {"ml": 0.001, "l": 1.0, "m3": 1000.0, "cm3": 0.001, "gal": 3.785411784}
_PRESSURE_TO_PA = {"pa": 1.0, "kpa": 1000.0, "bar": 100_000.0, "atm": 101_325.0, "mmhg": 133.322387415, "torr": 133.322387415}
_ENERGY_TO_JOULES = {"j": 1.0, "kj": 1000.0, "cal": 4.184, "kcal": 4184.0, "ev": 1.602176634e-19, "wh": 3600.0}
_LENGTH_TO_METERS = {"nm": 1e-9, "um": 1e-6, "mm": 0.001, "cm": 0.01, "m": 1.0, "km": 1000.0, "angstrom": 1e-10}


def _convert(value, source: str, target: str, table: dict, kind: str) -> float:
    amount = require_number(value, "value")
    src, dst = source.strip().lower(), target.strip().lower()
    if src not in table:
        raise ValidationError(f"unknown {kind} unit: {source!r} (known: {sorted(table)})")
    if dst not in table:
        raise ValidationError(f"unknown {kind} unit: {target!r} (known: {sorted(table)})")
    return amount * table[src] / table[dst]


def convert_mass(value, source: str, target: str) -> float:
    return _convert(value, source, target, _MASS_TO_GRAMS, "mass")


def convert_volume(value, source: str, target: str) -> float:
    return _convert(value, source, target, _VOLUME_TO_LITERS, "volume")


def convert_pressure(value, source: str, target: str) -> float:
    return _convert(value, source, target, _PRESSURE_TO_PA, "pressure")


def convert_energy(value, source: str, target: str) -> float:
    return _convert(value, source, target, _ENERGY_TO_JOULES, "energy")


def convert_length(value, source: str, target: str) -> float:
    return _convert(value, source, target, _LENGTH_TO_METERS, "length")


def convert_temperature(value, source: str, target: str) -> float:
    """Convert between Celsius (c), Fahrenheit (f), and Kelvin (k)."""
    amount = require_number(value, "value")
    src, dst = source.strip().lower(), target.strip().lower()
    if src not in {"c", "f", "k"} or dst not in {"c", "f", "k"}:
        raise ValidationError("temperature units must be 'c', 'f', or 'k'")
    if src == "c":
        kelvin = amount + 273.15
    elif src == "f":
        kelvin = (amount - 32.0) * 5.0 / 9.0 + 273.15
    else:
        kelvin = amount
    if kelvin < 0:
        raise ValidationError("temperature below absolute zero")
    if dst == "k":
        return kelvin
    if dst == "c":
        return kelvin - 273.15
    return (kelvin - 273.15) * 9.0 / 5.0 + 32.0


def supported_units() -> dict:
    return {
        "mass": sorted(_MASS_TO_GRAMS),
        "volume": sorted(_VOLUME_TO_LITERS),
        "pressure": sorted(_PRESSURE_TO_PA),
        "energy": sorted(_ENERGY_TO_JOULES),
        "length": sorted(_LENGTH_TO_METERS),
        "temperature": ["c", "f", "k"],
    }


def density(mass_g, volume_ml) -> float:
    """Density in g/mL."""
    return require_positive(mass_g, "mass_g") / require_positive(volume_ml, "volume_ml")
