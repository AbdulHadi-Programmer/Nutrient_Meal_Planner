"""Model, service and view tests (need the database)."""
from datetime import timedelta
from decimal import Decimal as D

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from nutrition.models import Food, NutritionalTarget
from tracking.models import FoodLog
from tracking.services import TrackingService

User = get_user_model()


def make_food(**kw):
    data = dict(name="Rice (cooked)", category="grains", serving_size=100,
                serving_unit="g", calories="200", protein="10",
                carbohydrates="20", fat="8")
    data.update(kw)
    return Food.objects.create(**data)


def make_user(name="alice"):
    return User.objects.create_user(username=name, password="StrongPass123!")


def set_target(user, cal=2000, pro=100, carb=250, fat=65):
    # Created directly so the test does not depend on a complete Profile.
    return NutritionalTarget.objects.create(
        user=user, daily_calories=cal, protein_grams=pro,
        carbohydrate_grams=carb, fat_grams=fat)


class FoodLogModelTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.food = make_food()
        self.today = timezone.localdate()

    def test_snapshot_scales_with_quantity(self):
        log = FoodLog.objects.create(user=self.user, food=self.food,
                                     quantity=150, date=self.today)
        self.assertEqual(log.calories, D("300.00"))
        self.assertEqual(log.protein, D("15.00"))
        self.assertEqual(log.carbohydrates, D("30.00"))
        self.assertEqual(log.fat, D("12.00"))

    def test_piece_unit(self):
        egg = make_food(name="Egg", serving_size=1, serving_unit="piece",
                        calories="78", protein="6.3", carbohydrates="0.6", fat="5.3")
        log = FoodLog.objects.create(user=self.user, food=egg, quantity=2, date=self.today)
        self.assertEqual(log.calories, D("156.00"))

    def test_snapshot_survives_food_edit(self):
        log = FoodLog.objects.create(user=self.user, food=self.food, quantity=100, date=self.today)
        self.food.calories = D("999")
        self.food.save()
        log.refresh_from_db()
        self.assertEqual(log.calories, D("200.00"))

    def test_zero_and_negative_quantity_rejected(self):
        for bad in (0, -5):
            log = FoodLog(user=self.user, food=self.food, quantity=bad, date=self.today)
            with self.assertRaises(ValidationError):
                log.full_clean()

    def test_far_future_date_rejected(self):
        log = FoodLog(user=self.user, food=self.food, quantity=10,
                      date=self.today + timedelta(days=5))
        with self.assertRaises(ValidationError):
            log.full_clean()


class ServiceTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.other = make_user("bob")
        self.food = make_food()
        self.today = timezone.localdate()
        self.service = TrackingService()

    def test_daily_totals_and_progress(self):
        set_target(self.user)
        self.service.log_food(self.user, self.food, D("300"), self.today)  # 600 kcal
        self.service.log_food(self.user, self.food, D("100"), self.today)  # 200 kcal
        progress = self.service.daily_progress(self.user, self.today)
        cal = progress.items[0]
        self.assertEqual(progress.entry_count, 2)
        self.assertEqual(cal.consumed, D("800.00"))
        self.assertEqual(cal.remaining, D("1200.00"))

    def test_other_days_and_other_users_not_counted(self):
        self.service.log_food(self.user, self.food, 100, self.today)
        self.service.log_food(self.user, self.food, 100, self.today - timedelta(days=1))
        self.service.log_food(self.other, self.food, 500, self.today)
        progress = self.service.daily_progress(self.user, self.today)
        self.assertEqual(progress.totals.calories, D("200.00"))

    def test_empty_day(self):
        progress = self.service.daily_progress(self.user, self.today)
        self.assertEqual(progress.entry_count, 0)
        self.assertEqual(progress.totals.calories, D("0"))

    def test_missing_target(self):
        self.service.log_food(self.user, self.food, 100, self.today)
        progress = self.service.daily_progress(self.user, self.today)
        self.assertFalse(progress.has_target)
        self.assertIsNone(progress.items[0].remaining)

    def test_over_target_creates_alert(self):
        set_target(self.user, cal=100)
        self.service.log_food(self.user, self.food, 300, self.today)
        progress = self.service.daily_progress(self.user, self.today)
        self.assertTrue(any("Calories" in a for a in progress.alerts))

    def test_update_recalculates(self):
        log = self.service.log_food(self.user, self.food, 100, self.today)
        self.service.update_log(self.user, log.pk, self.food, 200, self.today)
        log.refresh_from_db()
        self.assertEqual(log.calories, D("400.00"))

    def test_cannot_update_or_delete_other_users_log(self):
        log = self.service.log_food(self.user, self.food, 100, self.today)
        with self.assertRaises(FoodLog.DoesNotExist):
            self.service.update_log(self.other, log.pk, self.food, 1, self.today)
        with self.assertRaises(FoodLog.DoesNotExist):
            self.service.delete_log(self.other, log.pk)
        self.assertTrue(FoodLog.objects.filter(pk=log.pk).exists())

    def test_invalid_quantity_rejected(self):
        with self.assertRaises(ValidationError):
            self.service.log_food(self.user, self.food, 0, self.today)

    def test_history(self):
        self.service.log_food(self.user, self.food, 100, self.today)
        self.service.log_food(self.user, self.food, 100, self.today - timedelta(days=2))
        self.service.log_food(self.user, self.food, 100, self.today - timedelta(days=30))
        self.assertEqual(len(self.service.history(self.user, self.today)), 2)


class ViewTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.other = make_user("bob")
        self.food = make_food()
        self.today = timezone.localdate()
        self.client.login(username="alice", password="StrongPass123!")

    def post_add(self, **extra):
        data = {"food": self.food.pk, "quantity": "150", "date": self.today.isoformat()}
        data.update(extra)
        return self.client.post(reverse("tracking:add_food_log"), data)

    def test_login_required(self):
        self.client.logout()
        for name in ("food_diary", "add_food_log", "progress_dashboard"):
            response = self.client.get(reverse(f"tracking:{name}"))
            self.assertEqual(response.status_code, 302)
            self.assertIn("/login/", response["Location"])

    def test_pages_load(self):
        for name in ("food_diary", "add_food_log", "progress_dashboard"):
            self.assertEqual(self.client.get(reverse(f"tracking:{name}")).status_code, 200)

    def test_add_entry(self):
        response = self.post_add()
        self.assertEqual(response.status_code, 302)
        log = FoodLog.objects.get()
        self.assertEqual(log.user, self.user)
        self.assertEqual(log.calories, D("300.00"))

    def test_invalid_quantity_shows_error(self):
        for bad in ("0", "-3", "abc"):
            response = self.post_add(quantity=bad)
            self.assertEqual(response.status_code, 200)
            self.assertTrue(response.context["form"].errors)
        self.assertEqual(FoodLog.objects.count(), 0)

    def test_invalid_date_shows_error(self):
        self.assertEqual(self.post_add(date="not-a-date").status_code, 200)
        self.assertEqual(FoodLog.objects.count(), 0)

    def test_bad_date_query_falls_back_to_today(self):
        response = self.client.get(reverse("tracking:food_diary") + "?date=garbage")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["day"], self.today)

    def test_edit_entry(self):
        log = TrackingService().log_food(self.user, self.food, 100, self.today)
        response = self.client.post(
            reverse("tracking:edit_food_log", args=[log.pk]),
            {"food": self.food.pk, "quantity": "50", "date": self.today.isoformat()})
        self.assertEqual(response.status_code, 302)
        log.refresh_from_db()
        self.assertEqual(log.calories, D("100.00"))

    def test_delete_requires_post(self):
        log = TrackingService().log_food(self.user, self.food, 100, self.today)
        url = reverse("tracking:delete_food_log", args=[log.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertTrue(FoodLog.objects.filter(pk=log.pk).exists())
        self.assertEqual(self.client.post(url).status_code, 302)
        self.assertFalse(FoodLog.objects.filter(pk=log.pk).exists())

    def test_other_users_entries_hidden_and_protected(self):
        log = TrackingService().log_food(self.other, self.food, 100, self.today)
        diary = self.client.get(reverse("tracking:food_diary"))
        self.assertEqual(len(diary.context["entries"]), 0)
        self.assertEqual(self.client.get(reverse("tracking:edit_food_log", args=[log.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("tracking:edit_food_log", args=[log.pk]),
                         {"food": self.food.pk, "quantity": "1", "date": self.today.isoformat()}).status_code, 404)
        self.assertEqual(self.client.post(reverse("tracking:delete_food_log", args=[log.pk])).status_code, 404)
        self.assertTrue(FoodLog.objects.filter(pk=log.pk).exists())

    def test_dashboard_without_target_or_profile(self):
        response = self.client.get(reverse("tracking:progress_dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context["progress"].has_target)
        self.assertContains(response, "No daily targets yet")

    def test_dashboard_shows_over_target(self):
        set_target(self.user, cal=100)
        TrackingService().log_food(self.user, self.food, 300, self.today)
        response = self.client.get(reverse("tracking:progress_dashboard"))
        self.assertContains(response, "over your")
