import unittest

from nutrition.domain import ActivityLevel, BodyMetrics, Goal, Sex
from nutrition.calculators import HarrisBenedict, MifflinStJeor
from nutrition.factories import build_calculator, get_bmr_strategy
from nutrition.services import TargetService


def man(goal=Goal.MAINTAIN, rate=0.5, weight=80):
    return BodyMetrics(30, Sex.MALE, 180, weight, ActivityLevel.MODERATE, goal, rate)


def woman(goal=Goal.MAINTAIN, rate=0.5, weight=60):
    return BodyMetrics(25, Sex.FEMALE, 165, weight, ActivityLevel.LIGHT, goal, rate)


class BMRTests(unittest.TestCase):
    def test_mifflin_male(self):
        self.assertAlmostEqual(MifflinStJeor().bmr(man()), 1780.0)

    def test_mifflin_female(self):
        self.assertAlmostEqual(MifflinStJeor().bmr(woman()), 1345.25)

    def test_harris_male(self):
        self.assertAlmostEqual(HarrisBenedict().bmr(man()), 1853.632, places=3)


class TargetTests(unittest.TestCase):
    def setUp(self):
        self.calc = build_calculator("mifflin")

    def test_maintain_equals_tdee(self):
        t = self.calc.calculate_targets(man())
        self.assertEqual(t.tdee, 2759)       # 1780 x 1.55
        self.assertEqual(t.calories, 2759)

    def test_lose_applies_deficit(self):
        t = self.calc.calculate_targets(man(Goal.LOSE, rate=0.5))
        self.assertEqual(t.calories, 2209)   # 2759 - 550
        self.assertEqual(t.protein_g, 144)   # 1.8 g/kg x 80

    def test_gain_applies_surplus(self):
        t = self.calc.calculate_targets(man(Goal.GAIN, rate=0.25))
        self.assertEqual(t.calories, round(2759 + 0.25 * 7700 / 7))

    def test_normal_gain_rate_has_no_safety_note(self):
        t = self.calc.calculate_targets(man(Goal.GAIN, rate=0.5))   # 550 kcal, under the cap
        self.assertEqual(t.calories, round(2759 + 550))
        self.assertFalse(t.notes)

    def test_surplus_is_capped(self):
        t = self.calc.calculate_targets(man(Goal.GAIN, rate=1.0))   # would be 1100
        self.assertEqual(t.calories, 2759 + 700)
        self.assertTrue(t.notes)

    def test_deficit_is_capped(self):
        t = self.calc.calculate_targets(man(Goal.LOSE, rate=1.0))   # would be 1100
        self.assertEqual(t.calories, 2759 - 1000)
        self.assertTrue(t.notes)

    def test_calorie_floor(self):
        t = self.calc.calculate_targets(woman(Goal.LOSE, rate=1.0, weight=40))
        self.assertEqual(t.calories, 1200)
        self.assertTrue(t.notes)

    def test_macros_add_up_to_calories(self):
        t = self.calc.calculate_targets(man(Goal.LOSE))
        total = t.protein_g * 4 + t.carbs_g * 4 + t.fat_g * 9
        self.assertAlmostEqual(total, t.calories, delta=8)  # rounding only

    def test_invalid_input_rejected(self):
        with self.assertRaises(ValueError):
            BodyMetrics(5, Sex.MALE, 180, 80, ActivityLevel.LIGHT, Goal.LOSE)

    def test_unknown_formula(self):
        with self.assertRaises(ValueError):
            get_bmr_strategy("nope")

    def test_service_works_without_django(self):
        self.assertEqual(TargetService().calculate_targets(man()).tdee, 2759)


if __name__ == "__main__":
    unittest.main()