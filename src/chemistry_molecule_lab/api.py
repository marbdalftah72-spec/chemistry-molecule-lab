"""API-like in-process facade.

``LabAPI.call(operation, params)`` dispatches to subsystems and always
returns plain JSON-friendly dicts, so the same operations could later be
exposed over HTTP without changing the domain code.
"""

from __future__ import annotations

from . import (elements, formula, molecule, reactions, safety, solutions,
               spectroscopy, stoichiometry, thermo, units)
from .errors import UnknownOperationError, ValidationError
from .inventory import Inventory, StockItem
from .reporting import formulas_csv, formulas_markdown


class LabAPI:
    """Stateful facade holding one inventory plus stateless operations."""

    def __init__(self, inventory: Inventory | None = None):
        self.inventory = inventory or Inventory()
        self._operations = {
            "element": self._element,
            "elements": self._elements,
            "formula": self._formula,
            "molecule": self._molecule,
            "reaction": self._reaction,
            "ph": self._ph,
            "gas": self._gas,
            "molarity": self._molarity,
            "dilution": self._dilution,
            "gibbs": self._gibbs,
            "photon": self._photon,
            "convert": self._convert,
            "safety": self._safety,
            "report": self._report,
            "inventory_add": self._inventory_add,
            "inventory_summary": self._inventory_summary,
        }

    def operations(self) -> list[str]:
        return sorted(self._operations)

    def call(self, operation: str, params: dict | None = None) -> dict:
        handler = self._operations.get(operation)
        if handler is None:
            raise UnknownOperationError(
                f"unknown operation {operation!r}; known: {self.operations()}")
        params = params or {}
        if not isinstance(params, dict):
            raise ValidationError("params must be a dict")
        return {"operation": operation, "result": handler(params)}

    @staticmethod
    def _require(params: dict, key: str):
        if key not in params:
            raise ValidationError(f"missing required parameter {key!r}")
        return params[key]

    # -- handlers ---------------------------------------------------------
    def _element(self, params):
        return elements.get_element(self._require(params, "identifier")).to_dict()

    def _elements(self, params):
        query = params.get("query", "")
        category = params.get("category")
        found = (elements.elements_by_category(category) if category
                 else elements.search_elements(query))
        return {"count": len(found), "elements": [el.to_dict() for el in found]}

    def _formula(self, params):
        return formula.composition(self._require(params, "formula"))

    def _molecule(self, params):
        parsed = molecule.parse_smiles_like(self._require(params, "smiles"),
                                            name=params.get("name", "molecule"))
        return parsed.to_dict()

    def _reaction(self, params):
        reaction = reactions.parse_reaction(self._require(params, "equation"))
        result = reaction.to_dict()
        moles = params.get("moles")
        if moles:
            result["limiting"] = reaction.limiting_reagent(moles)
        return result

    def _ph(self, params):
        concentration = self._require(params, "hydrogen_concentration")
        value = solutions.ph(concentration)
        return {"ph": value, "classification": solutions.classify_ph(value),
                "poh": 14.0 - value}

    def _gas(self, params):
        moles = stoichiometry.ideal_gas_moles(
            self._require(params, "pressure_pa"),
            self._require(params, "volume_m3"),
            self._require(params, "temperature_k"))
        result = {"moles": moles}
        if params.get("formula"):
            result["mass_g"] = stoichiometry.mass_from_moles(params["formula"], moles)
        return result

    def _molarity(self, params):
        value = solutions.molarity(self._require(params, "formula"),
                                   self._require(params, "mass_g"),
                                   self._require(params, "volume_l"))
        return {"molarity_mol_per_l": value}

    def _dilution(self, params):
        value = stoichiometry.dilution_final_concentration(
            self._require(params, "c1"), self._require(params, "v1"),
            self._require(params, "v2"))
        return {"final_concentration": value}

    def _gibbs(self, params):
        value = thermo.gibbs_energy(self._require(params, "delta_h_kj"),
                                    self._require(params, "delta_s_j_per_k"),
                                    self._require(params, "temperature_k"))
        return {"delta_g_kj_per_mol": value,
                "spontaneous": thermo.is_spontaneous(value),
                "equilibrium_constant": thermo.equilibrium_constant(
                    value, params["temperature_k"])}

    def _photon(self, params):
        wavelength_nm = self._require(params, "wavelength_nm")
        metres = spectroscopy.wavelength_nm_to_m(wavelength_nm)
        return {
            "wavelength_nm": wavelength_nm,
            "frequency_hz": spectroscopy.frequency_from_wavelength(metres),
            "energy_j": spectroscopy.photon_energy_j(metres),
            "energy_ev": spectroscopy.photon_energy_ev(metres),
            "region": spectroscopy.spectral_region(wavelength_nm),
        }

    def _convert(self, params):
        kind = self._require(params, "kind")
        converters = {
            "mass": units.convert_mass, "volume": units.convert_volume,
            "pressure": units.convert_pressure, "energy": units.convert_energy,
            "length": units.convert_length, "temperature": units.convert_temperature,
        }
        if kind not in converters:
            raise ValidationError(f"unknown conversion kind {kind!r}")
        value = converters[kind](self._require(params, "value"),
                                 self._require(params, "source"),
                                 self._require(params, "target"))
        return {"value": value, "unit": params["target"]}

    def _safety(self, params):
        return safety.screen(self._require(params, "tags"))

    def _report(self, params):
        formulas = self._require(params, "formulas")
        fmt = params.get("format", "markdown")
        if fmt == "markdown":
            return {"format": fmt, "content": formulas_markdown(formulas)}
        if fmt == "csv":
            return {"format": fmt, "content": formulas_csv(formulas)}
        raise ValidationError("report format must be 'markdown' or 'csv'")

    def _inventory_add(self, params):
        item = StockItem(
            name=self._require(params, "name"),
            formula=self._require(params, "formula"),
            quantity_g=self._require(params, "quantity_g"),
            location=params.get("location", "general store"),
            reorder_level_g=params.get("reorder_level_g", 50.0),
            expiry=params.get("expiry"),
            hazard_tags=params.get("hazard_tags", []),
        )
        return self.inventory.add(item).to_dict()

    def _inventory_summary(self, params):
        return self.inventory.summary()
