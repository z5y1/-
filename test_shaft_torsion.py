"""Known-answer and input-validation tests for the shaft torsion calculator."""
import math
import unittest

from shaft_torsion import calculate_shaft, polar_moment_solid_shaft


class ShaftTorsionTests(unittest.TestCase):
    def test_example_one(self):
        result = calculate_shaft(100, 1.0, 20, 80, 80)
        self.assertAlmostEqual(result["shear_stress_mpa"], 63.661977, places=5)
        self.assertAlmostEqual(result["twist_deg"], 4.559453, places=5)
        self.assertAlmostEqual(result["factor_of_safety"], 1.256637, places=5)
        self.assertAlmostEqual(result["required_diameter_mm"], 18.533611, places=5)
        self.assertTrue(result["passes_allowable"])

    def test_example_two(self):
        result = calculate_shaft(50, 0.8, 25, 60, 80)
        self.assertAlmostEqual(result["shear_stress_mpa"], 16.297466, places=5)
        self.assertAlmostEqual(result["twist_deg"], 0.747021, places=5)
        self.assertAlmostEqual(result["factor_of_safety"], 3.681554, places=5)
        self.assertAlmostEqual(result["required_diameter_mm"], 16.190600, places=5)
        self.assertTrue(result["passes_allowable"])

    def test_rejects_invalid_value_in_every_input(self):
        valid = [100.0, 1.0, 20.0, 80.0, 80.0]
        for index, name in enumerate(
            ["torque", "length", "diameter", "allowable stress", "shear modulus"]
        ):
            for bad_value in (0.0, -1.0, float("nan"), float("inf")):
                values = valid.copy()
                values[index] = bad_value
                with self.subTest(input=name, value=bad_value):
                    with self.assertRaises(ValueError):
                        calculate_shaft(*values)

    def test_fails_allowable_stress_check_when_over_limit(self):
        result = calculate_shaft(100, 1.0, 10, 50, 80)
        self.assertFalse(result["passes_allowable"])

    def test_polar_moment(self):
        expected = math.pi * 0.02**4 / 32
        self.assertAlmostEqual(polar_moment_solid_shaft(0.02), expected)


if __name__ == "__main__":
    unittest.main()
