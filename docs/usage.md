# Usage

Set `PYTHONPATH=src` (or install with `pip install -e .`), then use the CLI
or import the package.

## CLI examples

```bash
python -m chemistry_molecule_lab element Fe
python -m chemistry_molecule_lab elements --category halogen
python -m chemistry_molecule_lab formula "Al2(SO4)3"
python -m chemistry_molecule_lab formula C6H12O6 --json
python -m chemistry_molecule_lab molecule "CC(=O)O"
python -m chemistry_molecule_lab reaction "CH4 + 2O2 -> CO2 + 2H2O"
python -m chemistry_molecule_lab ph 0.001
python -m chemistry_molecule_lab gas --pressure 101325 --volume 0.024 --temperature 298 --formula O2
python -m chemistry_molecule_lab molarity NaCl --mass 58.44 --volume 1
python -m chemistry_molecule_lab report H2O CO2 NaCl --format csv
python -m chemistry_molecule_lab api formula '{"formula": "H2O"}'
python -m chemistry_molecule_lab demo
```

Exit code is `0` on success, `1` for chemistry/validation errors, and `2`
for malformed JSON params to the `api` command (argparse also uses `2`).

## Python examples

```python
from chemistry_molecule_lab import (
    Inventory, LabAPI, StockItem, molar_mass, parse_formula, parse_reaction,
)

print(parse_formula("CuSO4.5H2O"))     # hydrate support
print(molar_mass("Ca(OH)2"))           # about 74.09

reaction = parse_reaction("2H2 + O2 -> 2H2O")
print(reaction.is_balanced())
print(reaction.limiting_reagent({"H2": 4.0, "O2": 1.0}))

inventory = Inventory([StockItem("Salt", "NaCl", 500, location="shelf A")])
inventory.consume("Salt", 25)
print(inventory.summary())

api = LabAPI(inventory)
print(api.call("ph", {"hydrogen_concentration": 1e-3}))
```

## Persistence

```python
from chemistry_molecule_lab import save_inventory, load_inventory

save_inventory(inventory, "inventory.json")   # atomic write
restored = load_inventory("inventory.json")
```

Experiment records work the same way with `Experiment`, `ExperimentLog`,
`save_experiments`, and `load_experiments`.
