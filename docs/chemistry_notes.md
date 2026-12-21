# Chemistry notes

Formulas and conventions used by the calculations, for reviewers.

- **Molar mass** sums rounded standard atomic masses times atom counts.
- **Empirical formula** divides counts by their greatest common divisor and
  prints Hill order: carbon first, hydrogen second, then alphabetical;
  without carbon, purely alphabetical (so `NaCl` prints as `ClNa`).
- **Degree of unsaturation** = C - (H + halogen)/2 + N/2 + 1.
- **Ideal gas**: PV = nRT with R = 8.314462618 J/(mol*K), SI units.
- **Dilution**: C1*V1 = C2*V2 in any consistent units.
- **pH** = -log10[H+]; pH + pOH = 14 at 25 °C. Weak-acid approximation
  [H+] = sqrt(Ka*C). Buffers use Henderson-Hasselbalch.
- **Gibbs energy**: ΔG = ΔH - TΔS; K from ΔG = -RT ln K.
- **Kinetics**: Arrhenius k = A*exp(-Ea/RT); first-order half-life ln2/k.
- **Photons**: E = hc/λ with exact SI h and c; 1 eV = 1.602176634e-19 J.
- **Beer-Lambert**: A = εlc; transmittance T = 10^(-A).
- **Atom economy**: mass of desired product / total reactant mass × 100,
  using the balanced equation's coefficients.
- **Ring count** for a molecular graph is the cyclomatic number
  bonds - atoms + connected components.

## Known limitations

- Element table covers common elements, not all 118; unknown symbols raise
  a clear error instead of guessing.
- The SMILES-like parser has no ring closures, aromatic atoms, charges, or
  stereochemistry.
- Safety screening is an educational tag system, not regulatory advice.
