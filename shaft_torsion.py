#!/usr/bin/env python3
"""Torsion analysis of a solid circular mechanical shaft."""

import argparse
import math
import sys


def validate_inputs(torque_nm, length_m, diameter_mm, allowable_mpa, shear_modulus_gpa):
    """Reject non-physical or unsafe-to-calculate input values."""
    values = {
        "torque": torque_nm,
        "length": length_m,
        "diameter": diameter_mm,
        "allowable shear stress": allowable_mpa,
        "shear modulus": shear_modulus_gpa,
    }
    for name, value in values.items():
        if not math.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be a finite number greater than zero.")


def polar_moment_solid_shaft(diameter_m):
    """Polar second moment of area J for a solid circular cross-section (m^4)."""
    return math.pi * diameter_m**4 / 32.0


def calculate_shaft(torque_nm, length_m, diameter_mm, allowable_mpa, shear_modulus_gpa):
    """Calculate torsional stress, twist, safety factor, and required diameter."""
    validate_inputs(torque_nm, length_m, diameter_mm, allowable_mpa, shear_modulus_gpa)

    diameter_m = diameter_mm / 1000.0
    shear_modulus_pa = shear_modulus_gpa * 1e9
    allowable_pa = allowable_mpa * 1e6
    polar_moment = polar_moment_solid_shaft(diameter_m)

    # Saint-Venant torsion relations for a prismatic, solid circular shaft.
    shear_stress_pa = 16.0 * torque_nm / (math.pi * diameter_m**3)
    twist_rad = torque_nm * length_m / (polar_moment * shear_modulus_pa)
    required_diameter_m = (16.0 * torque_nm / (math.pi * allowable_pa)) ** (1.0 / 3.0)

    return {
        "polar_moment_m4": polar_moment,
        "shear_stress_mpa": shear_stress_pa / 1e6,
        "twist_rad": twist_rad,
        "twist_deg": math.degrees(twist_rad),
        "factor_of_safety": allowable_pa / shear_stress_pa,
        "required_diameter_mm": required_diameter_m * 1000.0,
        "passes_allowable": shear_stress_pa <= allowable_pa,
    }


def build_parser():
    parser = argparse.ArgumentParser(
        description="Analyze the torsional strength and angle of twist of a solid circular shaft."
    )
    parser.add_argument("--torque", type=float, required=True, help="Applied torque in N.m")
    parser.add_argument("--length", type=float, required=True, help="Shaft length in m")
    parser.add_argument("--diameter", type=float, required=True, help="Shaft diameter in mm")
    parser.add_argument("--allowable", type=float, required=True, help="Allowable shear stress in MPa")
    parser.add_argument("--shear-modulus", type=float, default=80.0,
                        help="Shear modulus in GPa (default: 80, typical steel approximation)")
    return parser


def main():
    args = build_parser().parse_args()
    try:
        result = calculate_shaft(
            args.torque, args.length, args.diameter, args.allowable, args.shear_modulus
        )
    except ValueError as error:
        print(f"Input error: {error}", file=sys.stderr)
        return 2

    print("\nSOLID SHAFT TORSION ANALYSIS")
    print("----------------------------")
    print(f"Polar moment J       : {result['polar_moment_m4']:.6e} m^4")
    print(f"Maximum shear stress : {result['shear_stress_mpa']:.3f} MPa")
    print(f"Angle of twist       : {result['twist_deg']:.3f} degrees")
    print(f"Factor of safety     : {result['factor_of_safety']:.3f}")
    print(f"Required diameter    : {result['required_diameter_mm']:.3f} mm")
    status = "PASS" if result["passes_allowable"] else "FAIL"
    print(f"Allowable stress check: {status}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
