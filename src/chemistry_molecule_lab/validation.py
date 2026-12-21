"""Shared input-validation helpers used across subsystems."""

from __future__ import annotations

import math
from typing import Iterable

from .errors import ValidationError


def require_number(value, name: str) -> float:
    """Return ``value`` as float, rejecting bools, NaN, and infinities."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValidationError(f"{name} must be a number, got {type(value).__name__}")
    number = float(value)
    if math.isnan(number) or math.isinf(number):
        raise ValidationError(f"{name} must be finite, got {value!r}")
    return number


def require_positive(value, name: str) -> float:
    number = require_number(value, name)
    if number <= 0:
        raise ValidationError(f"{name} must be positive, got {number}")
    return number


def require_non_negative(value, name: str) -> float:
    number = require_number(value, name)
    if number < 0:
        raise ValidationError(f"{name} must be non-negative, got {number}")
    return number


def require_in_range(value, name: str, low: float, high: float) -> float:
    number = require_number(value, name)
    if not low <= number <= high:
        raise ValidationError(f"{name} must be between {low} and {high}, got {number}")
    return number


def require_non_empty_string(value, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{name} must be a non-empty string")
    return value.strip()


def require_positive_int(value, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValidationError(f"{name} must be a positive integer, got {value!r}")
    return value


def require_non_empty_iterable(value, name: str) -> list:
    if isinstance(value, (str, bytes)) or not isinstance(value, Iterable):
        raise ValidationError(f"{name} must be an iterable of items")
    items = list(value)
    if not items:
        raise ValidationError(f"{name} must not be empty")
    return items


def almost_equal(a: float, b: float, tolerance: float = 1e-9) -> bool:
    return abs(require_number(a, "a") - require_number(b, "b")) <= tolerance
