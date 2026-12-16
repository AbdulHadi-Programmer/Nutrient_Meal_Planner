import unittest
from decimal import Decimal
from types import SimpleNamespace

from nutrition.adapters import ProfileNotReady, metrics_from_profile # type: ignore
from nutrition.domain import ActivityLevel, Goal, Sex


def profile(**kw):
    base = dict(age=21, sex="M", height_cm=Decimal("172.0"), weight_kg=Decimal("70.0"),
                activity_level="light", goal="lose", target_rate=Decimal("0.50"))
    base.update(kw)
    return SimpleNamespace(**base)


class AdapterTests(unittest.TestCase):
    def test_maps_fields(self):
        m = metrics_from_profile(profile())
        self.assertEqual((m.sex, m.activity, m.goal), (Sex.MALE, ActivityLevel.LIGHT, Goal.LOSE))
        self.assertEqual((m.age, m.height_cm, m.weight_kg, m.weekly_rate_kg), (21, 172.0, 70.0, 0.5))

    def test_extra_maps_to_very_active(self):
        self.assertEqual(metrics_from_profile(profile(activity_level="extra")).activity,
                         ActivityLevel.VERY_ACTIVE)

    def test_missing_rate_uses_default(self):
        self.assertEqual(metrics_from_profile(profile(target_rate=None)).weekly_rate_kg, 0.5)

    def test_other_sex_is_rejected_with_message(self):
        with self.assertRaises(ProfileNotReady):
            metrics_from_profile(profile(sex="O"))

    def test_missing_body_data(self):
        with self.assertRaises(ProfileNotReady):
            metrics_from_profile(profile(weight_kg=None))


if __name__ == "__main__":
    unittest.main()