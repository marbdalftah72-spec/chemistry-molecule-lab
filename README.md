# Chemistry Molecule Lab

By Ammar — AI Engineer

A runnable standard-library-only Python platform for exploring
chemistry: elements, chemical formulas, molecular graphs, reactions,
stoichiometry, solutions, thermochemistry, spectroscopy, laboratory
inventory, safety screening, persistence, reporting, a command-line
interface, and an API-like in-process interface.

No third-party packages are required. Python 3.10 or newer is enough.

## Highlights

- Periodic-table data for common elements, with search and filtering.
- Recursive chemical-formula parser: `H2O`, `Ca(OH)2`, `Al2(SO4)3`,
  `C6H12O6`, hydrates such as `CuSO4·5H2O` (also `CuSO4.5H2O`).
- Molar mass, mass percent, empirical formula, atom counts.
- Molecular graph model with atoms, bonds, valence checks, degree,
  neighbours, connected components, ring-bond counting, and a small
  SMILES-like chain parser for simple organic strings (`CCO`, `CC(=O)O`).
- Reaction parsing, atom-balance checking, limiting reagent, theoretical
  and percent yield.
- Stoichiometry: moles, mass, particle counts, ideal-gas law, dilution.
- Solutions: molarity, molality, mass percent, pH / pOH, titration.
- Thermochemistry: Hess-style summation, Gibbs energy, equilibrium
  constant from Gibbs energy, heat capacity calculations.
- Spectroscopy: wavelength / frequency / photon energy, Beer-Lambert law,
  absorbance and transmittance.
- Unit conversions for mass, volume, temperature, pressure, energy.
- Laboratory inventory with stock levels, low-stock alerts, expiry checks.
- Safety screening from simple hazard tags (educational, not a substitute
  for official safety data sheets).
- JSON persistence for experiments and inventory.
- Markdown, plain-text, and CSV reporting.
- CLI (`python -m chemistry_molecule_lab ...`) and an API-like facade
  (`LabAPI`) that dispatches named operations and returns plain dicts,
  suitable for embedding behind a web layer later.

## Quick start

```bash
cd project53-chemistry-molecule-lab
export PYTHONPATH=src

python -m chemistry_molecule_lab element Fe
python -m chemistry_molecule_lab formula Ca(OH)2
python -m chemistry_molecule_lab formula C6H12O6 --json
python -m chemistry_molecule_lab reaction "2H2 + O2 -> 2H2O"
python -m chemistry_molecule_lab ph 0.001
python -m chemistry_molecule_lab gas --pressure 101325 --volume 0.024 --temperature 298
python -m chemistry_molecule_lab molecule CCO
python -m chemistry_molecule_lab report H2O CO2 NaCl
python -m chemistry_molecule_lab demo
```

## Python API

```python
from chemistry_molecule_lab import LabAPI, parse_formula, molar_mass

print(molar_mass("H2O"))            # about 18.015
print(parse_formula("Al2(SO4)3"))   # {'Al': 2, 'S': 3, 'O': 12}

api = LabAPI()
print(api.call("formula", {"formula": "C6H12O6"}))
print(api.call("ph", {"hydrogen_concentration": 1e-3}))
print(api.operations())             # list of supported operation names
```

## Project layout

```text
src/chemistry_molecule_lab/
    __init__.py        public re-exports
    __main__.py        python -m entry point
    errors.py          exception hierarchy
    elements.py        periodic-table data and queries
    formula.py         formula parser and composition analysis
    molecule.py        atom/bond graph and SMILES-like parser
    reactions.py       equation parsing, balance, yield
    stoichiometry.py   moles, gas law, limiting reagent helpers
    solutions.py       concentration, pH, titration
    thermo.py          enthalpy, Gibbs energy, equilibrium, heat
    spectroscopy.py    photons and Beer-Lambert law
    units.py           unit conversions
    validation.py      shared input validation
    inventory.py       laboratory stock management
    safety.py          hazard-tag screening
    persistence.py     JSON save/load for experiments and inventory
    reporting.py       text / Markdown / CSV reports
    api.py             API-like LabAPI facade
    cli.py             argparse command-line interface
tests/                 unittest suite (50+ tests)
docs/                  overview, usage, API reference, chemistry notes
examples/              runnable example script
```

## Running tests

```bash
cd project53-chemistry-molecule-lab
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Scope and limits

This is an educational / prototyping platform. Atomic masses are rounded
standard values. The SMILES-like parser intentionally covers only a small
subset (chains, branches, single/double/triple bonds, common atoms) and is
not a full cheminformatics toolkit. Safety screening is a teaching aid and
must never replace official safety data sheets or institutional procedures.

## License

MIT License.


## 🖼️ Project Snapshot

<p align="center"><img src="https://capsule-render.vercel.app/api?type=waving&color=0:11998e,100:38ef7d&height=160&section=header&text=Chemistry%20Molecule%20Lab&fontSize=36&fontColor=ffffff&animation=fadeIn" alt="Chemistry Molecule Lab cover" width="100%"/></p>

<p align="center"><a href="https://github.com/marbdalftah72-spec/chemistry-molecule-lab"><img src="https://github-readme-stats.vercel.app/api/pin/?username=marbdalftah72-spec&repo=chemistry-molecule-lab&theme=tokyonight&hide_border=true" alt="Chemistry Molecule Lab card"/></a></p>

<p align="center"><a href="https://marbdalftah72-spec.github.io/portfolio/">🌐 Portfolio</a> · <a href="https://github.com/marbdalftah72-spec">GitHub Profile</a></p>
