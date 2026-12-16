"""Audit the Task 4 reference values without a socket solver."""

from fractions import Fraction as Q
from math import hypot, isclose, sqrt
import unittest


def axial_equilibrium(count, fiber_stiffness, actuator_stiffness, command):
    """Find the zero of the force residual using exact rational bisection."""
    lower = min(command, 0)
    upper = max(command, 0)
    for _ in range(90):
        x = (lower + upper) / 2
        reaction = actuator_stiffness * (command - x)
        bundle = count * fiber_stiffness * max(x, 0)
        if reaction > bundle:
            lower = x
        else:
            upper = x
    x = (lower + upper) / 2
    tension = fiber_stiffness * max(x, 0)
    return x, tension, actuator_stiffness * (command - x)


class Benchmarks(unittest.TestCase):
    def compare(self, actual, expected, absolute):
        self.assertTrue(
            isclose(actual, expected, rel_tol=0, abs_tol=absolute + 1e-9 * abs(expected)),
            f"{actual} differs from {expected}",
        )

    def check_axial(self, count, stiffness, command, expected):
        actual = axial_equilibrium(count, Q(2), Q(stiffness), Q(command))
        for value, reference, absolute in zip(actual, expected, (1e-9, 1e-8, 1e-8)):
            self.compare(float(value), float(reference), absolute)
        self.compare(float(actual[2] - count * actual[1]), 0, 1e-8)
        return actual

    def test_displacement_and_force_clamps_A1_A2(self):
        self.assertEqual((Q(".3"), 2 * Q(".3"), 3 * 2 * Q(".3")), (Q(".3"), Q(".6"), Q("1.8")))
        self.assertEqual((Q(".3"), 2 * Q(".3"), 2 * 2 * Q(".3")), (Q(".3"), Q(".6"), Q("1.2")))
        load = Q("1.8")
        for count, x, tension in [(3, Q(".3"), Q(".6")), (2, Q(".45"), Q(".9"))]:
            with self.subTest(count=count):
                self.assertEqual(count * 2 * x, load)
                self.assertEqual(2 * x, tension)

    def test_finite_stiffness_A3_to_A7(self):
        _, pre_tension, pre_force = self.check_axial(3, 6, ".600", (".300", ".600", "1.800"))
        for retreat, x, tension, force in [
            ("0", ".360", ".720", "1.440"),
            (".050", ".330", ".660", "1.320"),
            (".100", ".300", ".600", "1.200"),
            (".150", ".270", ".540", "1.080"),
            (".600", "0", "0", "0"),
            (".650", "-.050", "0", "0"),
        ]:
            with self.subTest(retreat=retreat):
                _, tension_found, force_found = self.check_axial(
                    2, 6, Q(".600") - Q(retreat), (x, tension, force)
                )
                self.assertLess(force_found, pre_force)
                if Q(retreat) < Q(".1"):
                    self.assertGreater(tension_found, pre_tension)
                elif Q(retreat) > Q(".1"):
                    self.assertLess(tension_found, pre_tension)
                else:
                    self.compare(float(tension_found - pre_tension), 0, 1e-8)

    def test_threshold_A8(self):
        command = Q(".600")
        stiffness = 6
        pre_extension, pre_tension, pre_force = self.check_axial(3, stiffness, command, (".300", ".600", "1.800"))
        threshold = command * 2 / (stiffness + 3 * 2)
        self.assertEqual(threshold, Q(".1"))
        self.compare(float(pre_extension * 2 / stiffness), float(threshold), 1e-9)
        for sign in (-1, 1):
            with self.subTest(sign=sign):
                x = Q(".300") + sign * Q(".000006")
                tension = Q(".600") + sign * Q(".000012")
                force = Q("1.200") + sign * Q(".000024")
                retreat = threshold - sign * Q(".00001")
                _, tension_found, force_found = self.check_axial(
                    2, stiffness, command - retreat, (x, tension, force)
                )
                self.assertGreater(sign * (tension_found - pre_tension), Q(".00001"))
                self.assertLess(force_found, pre_force)

    def test_stiff_actuator_A9(self):
        stiffness = 6_000_000
        results = []
        for count, command, x, limit in [
            (3, ".600", Q(600000, 1000001), (".600", "1.200", "3.600")),
            (2, ".600", Q(900000, 1500001), (".600", "1.200", "2.400")),
            (2, ".550", Q(825000, 1500001), (".550", "1.100", "2.200")),
        ]:
            with self.subTest(count=count, command=command):
                actual = self.check_axial(count, stiffness, command, (x, 2 * x, 2 * count * x))
                for value, reference, absolute in zip(actual, limit, ("1e-6", "4e-6", "4e-6")):
                    self.assertLessEqual(abs(value - Q(reference)), Q(absolute))
                results.append(actual)
        intact, cut, _ = results
        self.assertTrue(0 < cut[0] - intact[0] < Q("2.01e-7"))
        self.assertGreater(cut[1], intact[1])
        self.assertLess(cut[2], intact[2])
        self.assertEqual(Q(".6") * 2 / (stiffness + 6), Q(1, 5000005))

    def test_prescribed_pose_G1(self):
        attachments = [(-1, 0), (1, 0), (1, 0), (0, 0)]
        anchors = [(-1, -1), (1, -1), (0.25, -1), (0, -1)]
        rest_lengths = [0.9, 0.9, 1.3, 0.8]
        for stage, cosine, sine, ascension, cut, tensions in [
            ("intact", 1, 0, 0, False, (0.1, 0.1, 0, 0.2)),
            ("cut", 1, 0, 0, True, (0.1, 0.1, 0, 0)),
            ("retreat", 24 / 25, 7 / 25, -0.1, True,
             (0, sqrt(3485) / 50 - 0.9, sqrt(18965) / 100 - 1.3, 0)),
        ]:
            with self.subTest(stage=stage):
                lateral_force, axial_force, moment = 0, 0, 0
                for index, ((s, z), (bs, bz), rest, target) in enumerate(
                    zip(attachments, anchors, rest_lengths, tensions)
                ):
                    lever_s = cosine * s - sine * z
                    lever_z = sine * s + cosine * z
                    ds = lever_s - bs
                    dz = lever_z + ascension - bz
                    length = hypot(ds, dz)
                    tension = 0 if cut and index == 3 else max(length - rest, 0)
                    self.compare(tension, target, 1e-8)
                    fs, fz = tension * ds / length, tension * dz / length
                    lateral_force += fs
                    axial_force += fz
                    moment += lever_s * fz - lever_z * fs
                    if stage == "retreat" and index == 0:
                        self.compare(length, sqrt(965) / 50, 1e-9)
                if stage == "retreat":
                    right, oblique = tensions[1:3]
                    target_s = -2 * right / sqrt(3485) + 71 * oblique / sqrt(18965)
                    target_z = 59 * right / sqrt(3485) + 118 * oblique / sqrt(18965)
                    target_moment = (24 * target_z - 7 * target_s) / 25
                    self.assertGreater(right, 0.1)
                    self.assertGreater(oblique, 0)
                else:
                    target_s, target_z, target_moment = 0, sum(tensions), 0
                for found, target in zip((lateral_force, axial_force, moment),
                                         (target_s, target_z, target_moment)):
                    self.compare(found, target, 1e-8)

    def test_equilibrated_rotation_G2(self):
        for stage, right_count, values in [
            ("intact", 2, (".4", "0", "0", ".2", ".2", ".8")),
            ("cut", 1, (".4", ".05", ".05", ".2", ".3", ".7")),
            ("retreat", 1, (".325", ".01875", ".04375", ".175", ".2625", ".6125")),
        ]:
            with self.subTest(stage=stage):
                command, q, theta, left, right, force = map(Q, values)
                self.assertGreater(left, 0)
                self.assertGreater(right, 0)
                self.assertEqual(left, Q(".2") + q - theta)
                self.assertEqual(right, Q(".2") + q + theta)
                self.assertEqual(force, 2 * (command - q))
                self.assertEqual(force, 2 * left + right_count * right)
                self.assertEqual(2 * theta + right_count * right - 2 * left, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
