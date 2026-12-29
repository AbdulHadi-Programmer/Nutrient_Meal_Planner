from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase

from accounts.models import Profile
from nutrition.models import Food, NutritionalTarget
from nutrition.repositories import FoodRepository


def make_food(**kw):
    data = dict(name="Rice (cooked)", category="grains", serving_size=100,
                serving_unit="g", calories="130", protein="2.7", carbohydrates="28", fat="0.3")
    data.update(kw)
    return Food(**data)


class FoodTests(TestCase):
    def test_nutrition_scales_with_quantity(self):
        food = make_food()
        food.save()
        n = food.nutrition_for(250)  # 2.5 servings
        self.assertEqual(n["calories"], Decimal("325.00"))
        self.assertEqual(n["protein"], Decimal("6.75"))

    def test_zero_quantity_rejected(self):
        with self.assertRaises(ValueError):
            make_food().nutrition_for(0)

    def test_negative_nutrient_rejected(self):
        with self.assertRaises(ValidationError):
            make_food(calories=-5).full_clean()

    def test_zero_serving_size_rejected(self):
        with self.assertRaises(ValidationError):
            make_food(serving_size=0).full_clean()

    def test_macros_cannot_outweigh_serving(self):
        with self.assertRaises(ValidationError):
            make_food(serving_size=50, protein=30, carbohydrates=30, fat=5).full_clean()

    def test_impossible_calories_rejected(self):
        with self.assertRaises(ValidationError):
            make_food(serving_size=10, calories=500, protein=0, carbohydrates=0, fat=0).full_clean()

    def test_duplicate_name_ignores_case(self):
        make_food().save()
        with self.assertRaises(ValidationError):
            make_food(name="rice (COOKED)").full_clean()

    def test_vegan_implies_vegetarian(self):
        food = make_food(is_vegan=True)
        food.full_clean()
        self.assertTrue(food.is_vegetarian)

    def test_search_by_name(self):
        make_food().save()
        make_food(name="Chicken breast", category="protein").save()
        repo = FoodRepository()
        self.assertEqual([f.name for f in repo.search("chick")], ["Chicken breast"])
        self.assertEqual(repo.search("").count(), 2)
        self.assertEqual(repo.search("pizza").count(), 0)


class StoredTargetTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("hadi", password="x")
        self.profile = Profile.objects.get(user=self.user) if Profile.objects.filter(user=self.user).exists() \
            else Profile.objects.create(user=self.user)

    def fill(self, **kw):
        data = dict(age=21, sex="M", height_cm=172, weight_kg=70,
                    activity_level="light", goal="maintain")
        data.update(kw)
        for k, v in data.items():
            setattr(self.profile, k, v)
        self.profile.save()

    def count(self):
        return NutritionalTarget.objects.filter(user=self.user).count()

    def test_incomplete_profile_stores_nothing(self):
        self.assertEqual(self.count(), 0)

    def test_complete_profile_stores_target(self):
        self.fill()
        self.assertEqual(self.count(), 1)

    def test_saving_same_profile_does_not_duplicate(self):
        self.fill()
        self.profile.save()
        self.assertEqual(self.count(), 1)

    def test_changing_weight_stores_new_target(self):
        self.fill()
        self.fill(weight_kg=80)
        self.assertEqual(self.count(), 2)
        self.assertEqual(NutritionalTarget.objects.first().user, self.user)

    def test_out_of_range_profile_is_ignored(self):
        self.fill(age=5)
        self.assertEqual(self.count(), 0)


class SeedFixtureTests(TestCase):
    """The seed file bypasses Food.clean() when loaded, so check it here."""
    fixtures = ["foods"]

    def test_fixture_has_enough_valid_foods(self):
        foods = Food.objects.all()
        self.assertGreaterEqual(foods.count(), 50)
        for food in foods:
            food.full_clean()