import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from chemistry_molecule_lab import (solutions, spectroscopy, stoichiometry,  # noqa: E402
                                    thermo, units)
from chemistry_molecule_lab.errors import ValidationError  # noqa: E402


class TestStoichiometry(unittest.TestCase):
    def test_moles_mass_round_trip(self):
        moles = stoichiometry.moles_from_mass("H2O", 36.03)
        self.assertAlmostEqual(moles, 2.0, places=2)
        self.assertAlmostEqual(stoichiometry.mass_from_moles("H2O", moles), 36.03, places=2)

    def test_particles(self):
        self.assertAlmostEqual(stoichiometry.particles_from_moles(1.0),
                               stoichiometry.AVOGADRO)
        self.assertAlmostEqual(stoichiometry.moles_from_particles(stoichiometry.AVOGADRO), 1.0)

    def test_ideal_gas(self):
        moles = stoichiometry.ideal_gas_moles(101325, 0.024465, 298.15)
        self.assertAlmostEqual(moles, 1.0, places=2)
        pressure = stoichiometry.ideal_gas_pressure(1.0, 0.024465, 298.15)
        self.assertAlmostEqual(pressure, 101325, delta=200)

    def test_ideal_gas_volume_temperature(self):
        volume = stoichiometry.ideal_gas_volume(1.0, 101325, 273.15)
        self.assertAlmostEqual(volume, 0.022414, places=4)
        temp = stoichiometry.ideal_gas_temperature(1.0, 101325, volume)
        self.assertAlmostEqual(temp, 273.15, places=2)

    def test_dilution(self):
        self.assertAlmostEqual(stoichiometry.dilution_final_concentration(2.0, 0.05, 0.5), 0.2)
        self.assertAlmostEqual(stoichiometry.dilution_final_volume(2.0, 0.05, 0.2), 0.5)

    def test_invalid_inputs(self):
        with self.assertRaises(ValidationError):
            stoichiometry.moles_from_mass("H2O", -1)
        with self.assertRaises(ValidationError):
            stoichiometry.ideal_gas_moles(0, 1, 300)


class TestSolutions(unittest.TestCase):
    def test_molarity(self):
        # 58.44 g NaCl in 1 L is about 1 mol/L.
        self.assertAlmostEqual(solutions.molarity("NaCl", 58.44, 1.0), 1.0, places=2)

    def test_mass_for_molarity(self):
        self.assertAlmostEqual(solutions.mass_for_molarity("NaCl", 0.5, 2.0), 58.44, places=1)

    def test_ph(self):
        self.assertAlmostEqual(solutions.ph(1e-3), 3.0)
        self.assertAlmostEqual(solutions.hydrogen_concentration(3.0), 1e-3)
        self.assertEqual(solutions.classify_ph(3.0), "acidic")
        self.assertEqual(solutions.classify_ph(7.0), "near neutral")
        self.assertEqual(solutions.classify_ph(11.0), "basic")

    def test_buffer_ph(self):
        self.assertAlmostEqual(solutions.buffer_ph(4.76, 0.1, 0.1), 4.76)

    def test_titration(self):
        self.assertAlmostEqual(
            solutions.titration_unknown_molarity(0.1, 0.025, 0.05), 0.05)

    def test_colligative(self):
        self.assertAlmostEqual(solutions.freezing_point_depression(1.86, 1.0, 2.0), 3.72)
        self.assertGreater(solutions.osmotic_pressure(1.0, 298.15), 2_000_000)


class TestThermo(unittest.TestCase):
    def test_reaction_enthalpy_and_hess(self):
        self.assertEqual(thermo.reaction_enthalpy({"CO2": -393.5}, {"C": 0.0, "O2": 0.0}), -393.5)
        self.assertEqual(thermo.hess_sum([-100.0, 40.0, -10.0]), -70.0)

    def test_gibbs_and_spontaneity(self):
        dg = thermo.gibbs_energy(-100.0, -100.0, 298.0)
        self.assertAlmostEqual(dg, -70.2, places=1)
        self.assertTrue(thermo.is_spontaneous(dg))
        self.assertFalse(thermo.is_spontaneous(5.0))

    def test_equilibrium_constant_round_trip(self):
        k = thermo.equilibrium_constant(-5.708, 298.15)
        self.assertAlmostEqual(k, 10.0, delta=0.2)
        self.assertAlmostEqual(thermo.delta_g_from_k(k, 298.15), -5.708, places=2)

    def test_heat(self):
        self.assertAlmostEqual(thermo.heat_required(100, 4.184, 10), 4184.0)
        self.assertAlmostEqual(thermo.final_temperature(100, 4.184, 4184, 20), 30.0)

    def test_kinetics(self):
        self.assertAlmostEqual(thermo.half_life_first_order(0.693), 1.0, places=2)
        self.assertAlmostEqual(thermo.first_order_remaining(100, 0.693, 1.0), 50.0, delta=0.2)
        self.assertGreater(thermo.arrhenius_rate(1e13, 50000, 400),
                           thermo.arrhenius_rate(1e13, 50000, 300))


class TestSpectroscopyAndUnits(unittest.TestCase):
    def test_photon(self):
        metres = spectroscopy.wavelength_nm_to_m(500)
        self.assertAlmostEqual(spectroscopy.photon_energy_ev(metres), 2.48, delta=0.02)
        self.assertEqual(spectroscopy.spectral_region(500), "visible")
        self.assertEqual(spectroscopy.visible_color(530), "green")
        self.assertEqual(spectroscopy.spectral_region(200), "ultraviolet")

    def test_beer_lambert(self):
        absorbance = spectroscopy.absorbance(1000, 1.0, 0.001)
        self.assertAlmostEqual(absorbance, 1.0)
        self.assertAlmostEqual(spectroscopy.transmittance(1.0), 0.1)
        self.assertAlmostEqual(
            spectroscopy.concentration_from_absorbance(1.0, 1000, 1.0), 0.001)
        self.assertAlmostEqual(spectroscopy.absorbance_from_transmittance(0.1), 1.0)

    def test_unit_conversions(self):
        self.assertAlmostEqual(units.convert_mass(1, "kg", "g"), 1000.0)
        self.assertAlmostEqual(units.convert_volume(1000, "ml", "l"), 1.0)
        self.assertAlmostEqual(units.convert_pressure(1, "atm", "pa"), 101325.0)
        self.assertAlmostEqual(units.convert_energy(1, "kcal", "j"), 4184.0)
        self.assertAlmostEqual(units.convert_length(1, "m", "cm"), 100.0)

    def test_temperature_conversion(self):
        self.assertAlmostEqual(units.convert_temperature(100, "c", "f"), 212.0)
        self.assertAlmostEqual(units.convert_temperature(0, "c", "k"), 273.15)
        with self.assertRaises(ValidationError):
            units.convert_temperature(-500, "c", "k")

    def test_unknown_unit(self):
        with self.assertRaises(ValidationError):
            units.convert_mass(1, "stone", "g")


if __name__ == "__main__":
    unittest.main()
