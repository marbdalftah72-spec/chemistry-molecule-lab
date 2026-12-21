# API reference

## LabAPI facade

`LabAPI(inventory=None)` holds one inventory and dispatches named
operations. Every call returns `{"operation": name, "result": {...}}` with
JSON-friendly values. Unknown operations raise `UnknownOperationError`;
missing parameters raise `ValidationError`.

| Operation | Required params | Optional params | Result highlights |
|---|---|---|---|
| `element` | `identifier` | | element dict |
| `elements` | | `query`, `category` | `count`, `elements` |
| `formula` | `formula` | | composition dict |
| `molecule` | `smiles` | `name` | atoms, bonds, formulas, warnings |
| `reaction` | `equation` | `moles` | balance, imbalance, limiting reagent |
| `ph` | `hydrogen_concentration` | | `ph`, `poh`, `classification` |
| `gas` | `pressure_pa`, `volume_m3`, `temperature_k` | `formula` | `moles`, optional `mass_g` |
| `molarity` | `formula`, `mass_g`, `volume_l` | | `molarity_mol_per_l` |
| `dilution` | `c1`, `v1`, `v2` | | `final_concentration` |
| `gibbs` | `delta_h_kj`, `delta_s_j_per_k`, `temperature_k` | | `delta_g_kj_per_mol`, `spontaneous`, `equilibrium_constant` |
| `photon` | `wavelength_nm` | | frequency, energy, region |
| `convert` | `kind`, `value`, `source`, `target` | | converted `value`, `unit` |
| `safety` | `tags` | | risk level, guidance, disclaimer |
| `report` | `formulas` | `format` (`markdown`/`csv`) | report `content` |
| `inventory_add` | `name`, `formula`, `quantity_g` | `location`, `reorder_level_g`, `expiry`, `hazard_tags` | stored item dict |
| `inventory_summary` | | | counts, low stock, expired, items |

`api.operations()` returns the sorted list of operation names.

## Direct module functions

The package root re-exports the most common entry points
(`parse_formula`, `molar_mass`, `composition`, `get_element`,
`parse_smiles_like`, `parse_reaction`, `Inventory`, `StockItem`,
`Experiment`, `screen`, `ph`, `molarity`, and the error types).
Subsystem modules expose the full surface; see each module's docstrings.

## Errors

All package errors derive from `ChemistryError`:
`ValidationError`, `UnknownElementError`, `FormulaParseError`,
`MoleculeError`, `ReactionError`, `InventoryError`, `PersistenceError`,
`UnknownOperationError`. Several also derive from `ValueError`/`KeyError`
so existing `except ValueError` code keeps working.
