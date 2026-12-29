from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from nutrition.models import Food


class FoodPageTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("student", password="x")
        self.food = Food.objects.create(
            name="Boiled rice", category="grains", serving_size=100,
            calories=130, protein=2.7, carbohydrates=28, fat=0.3)

    def test_login_required(self):
        response = self.client.get(reverse("food_list"))
        self.assertEqual(response.status_code, 302)

    def test_search_by_name(self):
        self.client.force_login(self.user)
        self.assertContains(self.client.get("/nutrition/foods/?q=RICE"), "Boiled rice")
        self.assertContains(self.client.get("/nutrition/foods/?q=zzz"), "No food found")

    def test_details(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("food_detail", args=[self.food.pk]))
        self.assertContains(response, "130 kcal")
        self.assertContains(response, "100 g")
        self.assertEqual(self.client.get("/nutrition/foods/999/").status_code, 404)

    def test_staff_sees_manage_link(self):
        self.client.force_login(self.user)
        self.assertNotContains(self.client.get(reverse("food_list")), "Manage foods")
        self.user.is_staff = True
        self.user.save()
        self.assertContains(self.client.get(reverse("food_list")), "Manage foods")
