"""JSON persistence for inventories and experiment records."""

from __future__ import annotations

import json
import os
import tempfile
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from .errors import PersistenceError
from .inventory import Inventory
from .validation import require_non_empty_string


def _atomic_write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, ensure_ascii=False, sort_keys=True)
            handle.write("\n")
        os.replace(tmp_name, path)
    except OSError as exc:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise PersistenceError(f"could not write {path}: {exc}") from exc
    return path


def _read_json(path: Path) -> dict:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise PersistenceError(f"could not read {path}: {exc}") from exc
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise PersistenceError(f"invalid JSON in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise PersistenceError(f"expected a JSON object in {path}")
    return data


def save_inventory(inventory: Inventory, path) -> Path:
    payload = {"kind": "inventory", "version": 1, **inventory.to_dict()}
    return _atomic_write_json(Path(path), payload)


def load_inventory(path) -> Inventory:
    data = _read_json(Path(path))
    if data.get("kind") not in (None, "inventory"):
        raise PersistenceError(f"{path} does not contain an inventory")
    return Inventory.from_dict(data)


@dataclass
class Experiment:
    title: str
    objective: str = ""
    formulas: list[str] = field(default_factory=list)
    observations: list[str] = field(default_factory=list)
    results: dict = field(default_factory=dict)
    created_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(timespec="seconds"))

    def __post_init__(self):
        self.title = require_non_empty_string(self.title, "title")

    def add_observation(self, text: str) -> None:
        self.observations.append(require_non_empty_string(text, "observation"))

    def record_result(self, key: str, value) -> None:
        self.results[require_non_empty_string(key, "key")] = value

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Experiment":
        allowed = {"title", "objective", "formulas", "observations",
                   "results", "created_at"}
        return cls(**{k: v for k, v in data.items() if k in allowed})


class ExperimentLog:
    """An ordered collection of experiments with JSON round-tripping."""

    def __init__(self, experiments=None):
        self._experiments: list[Experiment] = list(experiments or [])

    def __len__(self) -> int:
        return len(self._experiments)

    def add(self, experiment: Experiment) -> Experiment:
        self._experiments.append(experiment)
        return experiment

    def all(self) -> list[Experiment]:
        return list(self._experiments)

    def find(self, title_fragment: str) -> list[Experiment]:
        needle = title_fragment.strip().lower()
        return [e for e in self._experiments if needle in e.title.lower()]

    def to_dict(self) -> dict:
        return {"experiments": [e.to_dict() for e in self._experiments]}

    @classmethod
    def from_dict(cls, data: dict) -> "ExperimentLog":
        return cls(Experiment.from_dict(e) for e in data.get("experiments", []))


def save_experiments(log: ExperimentLog, path) -> Path:
    payload = {"kind": "experiments", "version": 1, **log.to_dict()}
    return _atomic_write_json(Path(path), payload)


def load_experiments(path) -> ExperimentLog:
    data = _read_json(Path(path))
    if data.get("kind") not in (None, "experiments"):
        raise PersistenceError(f"{path} does not contain experiments")
    return ExperimentLog.from_dict(data)
