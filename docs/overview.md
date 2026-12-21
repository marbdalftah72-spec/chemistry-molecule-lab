# Overview

Chemistry Molecule Lab is a standard-library-only Python platform organised
as cooperating subsystems. Each subsystem is a module in
`src/chemistry_molecule_lab/` and can be used on its own; the CLI and the
API-like `LabAPI` facade compose them.

| Subsystem | Module | Responsibility |
|---|---|---|
| Elements | `elements.py` | Periodic-table data, lookup, search, filters |
| Formulas | `formula.py` | Recursive parser, molar mass, composition |
| Molecules | `molecule.py` | Atom/bond graph, SMILES-like subset parser |
| Reactions | `reactions.py` | Equation parsing, balance, limiting reagent, yield |
| Stoichiometry | `stoichiometry.py` | Moles, particles, ideal gas, dilution |
| Solutions | `solutions.py` | Molarity, pH, buffers, titration, colligative |
| Thermo | `thermo.py` | Enthalpy, Gibbs energy, equilibrium, kinetics |
| Spectroscopy | `spectroscopy.py` | Photons, spectral regions, Beer-Lambert |
| Units | `units.py` | Mass/volume/pressure/energy/length/temperature |
| Inventory | `inventory.py` | Stock, reorder levels, expiry, search |
| Safety | `safety.py` | Educational hazard-tag screening |
| Persistence | `persistence.py` | Atomic JSON save/load, experiment log |
| Reporting | `reporting.py` | Text, Markdown, CSV reports |
| API | `api.py` | `LabAPI.call(operation, params)` dispatch |
| CLI | `cli.py` | argparse command-line interface |
| Validation | `validation.py` | Shared numeric/string validation |
| Errors | `errors.py` | Exception hierarchy rooted at `ChemistryError` |

## Design principles

- **No dependencies.** Everything runs on Python 3.10+ standard library.
- **Plain data at boundaries.** API and reporting layers return dicts,
  strings, and numbers, so results are JSON-friendly.
- **Validation first.** Numeric helpers reject booleans, NaN, infinities,
  and out-of-range values with `ValidationError`.
- **Honest scope.** Rounded atomic masses, a teaching SMILES subset, and
  educational safety screening are documented as such; nothing pretends to
  be a full cheminformatics toolkit or a safety authority.
