"""Laboratory inventory: stock levels, alerts, and expiry checks."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import date

from .errors import InventoryError
from .formula import parse_formula
from .safety import screen
from .validation import require_non_empty_string, require_non_negative


@dataclass
class StockItem:
    name: str
    formula: str
    quantity_g: float
    location: str = "general store"
    reorder_level_g: float = 50.0
    expiry: str | None = None  # ISO date YYYY-MM-DD
    hazard_tags: list[str] = field(default_factory=list)

    def __post_init__(self):
        self.name = require_non_empty_string(self.name, "name")
        parse_formula(self.formula)  # validates the formula
        self.quantity_g = require_non_negative(self.quantity_g, "quantity_g")
        self.reorder_level_g = require_non_negative(self.reorder_level_g, "reorder_level_g")
        if self.expiry is not None:
            date.fromisoformat(self.expiry)  # raises ValueError if malformed
        if self.hazard_tags:
            screen(self.hazard_tags)  # validates tags

    @property
    def is_low(self) -> bool:
        return self.quantity_g <= self.reorder_level_g

    def is_expired(self, on: date | None = None) -> bool:
        if self.expiry is None:
            return False
        return date.fromisoformat(self.expiry) < (on or date.today())

    def to_dict(self) -> dict:
        data = asdict(self)
        data["is_low"] = self.is_low
        data["is_expired"] = self.is_expired()
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "StockItem":
        allowed = {"name", "formula", "quantity_g", "location",
                   "reorder_level_g", "expiry", "hazard_tags"}
        return cls(**{k: v for k, v in data.items() if k in allowed})


class Inventory:
    """A small in-memory inventory keyed by item name (case-insensitive)."""

    def __init__(self, items=None):
        self._items: dict[str, StockItem] = {}
        for item in items or []:
            self.add(item)

    def __len__(self) -> int:
        return len(self._items)

    def __contains__(self, name: str) -> bool:
        return name.strip().lower() in self._items

    def add(self, item: StockItem) -> StockItem:
        key = item.name.lower()
        if key in self._items:
            raise InventoryError(f"item {item.name!r} already exists; use restock()")
        self._items[key] = item
        return item

    def get(self, name: str) -> StockItem:
        try:
            return self._items[name.strip().lower()]
        except KeyError:
            raise InventoryError(f"no inventory item named {name!r}") from None

    def remove(self, name: str) -> StockItem:
        item = self.get(name)
        del self._items[item.name.lower()]
        return item

    def restock(self, name: str, amount_g) -> StockItem:
        item = self.get(name)
        amount = require_non_negative(amount_g, "amount_g")
        if amount == 0:
            raise InventoryError("restock amount must be positive")
        item.quantity_g += amount
        return item

    def consume(self, name: str, amount_g) -> StockItem:
        item = self.get(name)
        amount = require_non_negative(amount_g, "amount_g")
        if amount == 0:
            raise InventoryError("consume amount must be positive")
        if amount > item.quantity_g:
            raise InventoryError(
                f"insufficient stock of {item.name!r}: have {item.quantity_g} g, "
                f"requested {amount} g")
        item.quantity_g -= amount
        return item

    def items(self) -> list[StockItem]:
        return sorted(self._items.values(), key=lambda i: i.name.lower())

    def low_stock(self) -> list[StockItem]:
        return [item for item in self.items() if item.is_low]

    def expired(self, on: date | None = None) -> list[StockItem]:
        return [item for item in self.items() if item.is_expired(on)]

    def total_mass_g(self) -> float:
        return sum(item.quantity_g for item in self._items.values())

    def search(self, query: str) -> list[StockItem]:
        needle = query.strip().lower()
        return [item for item in self.items()
                if needle in item.name.lower() or needle in item.formula.lower()
                or needle in item.location.lower()]

    def summary(self) -> dict:
        return {
            "item_count": len(self),
            "total_mass_g": self.total_mass_g(),
            "low_stock": [item.name for item in self.low_stock()],
            "expired": [item.name for item in self.expired()],
            "items": [item.to_dict() for item in self.items()],
        }

    def to_dict(self) -> dict:
        return {"items": [asdict(item) for item in self.items()]}

    @classmethod
    def from_dict(cls, data: dict) -> "Inventory":
        return cls(StockItem.from_dict(entry) for entry in data.get("items", []))
