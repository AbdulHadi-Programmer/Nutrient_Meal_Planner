from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from accounts.models import Profile
from nutrition.models import Food

User = get_user_model()


def make_user(name, weight="70", staff=False):
    user = User.objects.create_user(name, password="pw-12345-x", is_staff=staff)
    profile, _ = Profile.objects.get_or_create(user=user)
    profile.age, profile.sex, profile.height_cm = 21, "M", "172"
    profile.weight_kg, profile.activity_level, profile.goal = weight, "light", "maintain"
    profile.save()
    return user


class FoodPageTests(TestCase):
    def setUp(self):
        self.user = make_user("hadi")
        self.rice = Food.objects.create(
            name="White rice, cooked", category="grains", serving_size="100",
            serving_unit="g", calories="130", protein="2.7",
            carbohydrates="28", fat="0.3")
        Food.objects.create(
            name="Chicken breast, cooked", category="protein", serving_size="100",
            serving_unit="g", calories="165", protein="31",
            carbohydrates="0", fat="3.6")
        self.client.login(username="hadi", password="pw-12345-x")

    def test_pages_require_login(self):
        self.client.logout()
        for name, args in [("targets", []), ("food_search", []),
                           ("food_detail", [self.rice.food_id])]:
            resp = self.client.get(reverse(name, args=args))
            self.assertEqual(resp.status_code, 302, name)
            self.assertIn("login", resp.url)

    def test_search_finds_by_name_ignoring_case(self):
        resp = self.client.get(reverse("food_search"), {"q": "CHICK"})
        self.assertContains(resp, "Chicken breast")
        self.assertNotContains(resp, "White rice")

    def test_empty_search_lists_everything(self):
        resp = self.client.get(reverse("food_search"))
        self.assertContains(resp, "White rice")
        self.assertContains(resp, "Chicken breast")

    def test_search_with_no_match_says_so(self):
        resp = self.client.get(reverse("food_search"), {"q": "pizza"})
        self.assertContains(resp, "Nothing matches")

    def test_detail_defaults_to_one_serving(self):
        resp = self.client.get(reverse("food_detail", args=[self.rice.food_id]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "130.00 kcal")

    def test_detail_scales_with_quantity(self):
        resp = self.client.get(reverse("food_detail", args=[self.rice.food_id]),
                               {"quantity": "250"})
        self.assertContains(resp, "325.00 kcal")

    def test_detail_rejects_bad_quantity(self):
        for bad in ("abc", "0", "-5", "999999"):
            resp = self.client.get(reverse("food_detail", args=[self.rice.food_id]),
                                   {"quantity": bad})
            self.assertEqual(resp.status_code, 200)
            self.assertIsNotNone(resp.context["error"], bad)
            self.assertIsNone(resp.context["scaled"], bad)

    def test_missing_food_is_404(self):
        self.assertEqual(self.client.get(reverse("food_detail", args=[9999])).status_code, 404)


class PrivacyAndAdminTests(TestCase):
    def test_user_only_sees_their_own_targets(self):
        make_user("alice", weight="60")
        make_user("bob", weight="90")
        self.client.login(username="bob", password="pw-12345-x")
        resp = self.client.get(reverse("targets"))
        self.assertEqual(resp.context["profile"].user.username, "bob")
        self.assertEqual(resp.context["targets"].protein_g, round(90 * 1.6))

    def test_ordinary_user_cannot_use_admin(self):
        make_user("hadi")
        self.client.login(username="hadi", password="pw-12345-x")
        resp = self.client.get(reverse("admin:nutrition_food_changelist"))
        self.assertEqual(resp.status_code, 302)
        self.assertIn("login", resp.url)

    def test_staff_can_open_food_admin(self):
        make_user("boss", staff=True)
        User.objects.filter(username="boss").update(is_superuser=True)
        self.client.login(username="boss", password="pw-12345-x")
        resp = self.client.get(reverse("admin:nutrition_food_changelist"))
        self.assertEqual(resp.status_code, 200)