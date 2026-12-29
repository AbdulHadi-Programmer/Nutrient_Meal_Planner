"""Data access layer: every database query lives here."""
from .models import Food, NutritionalTarget


class FoodRepository:
    def all(self):
        return Food.objects.all()

    def search(self, query):
        """FR-23: case-insensitive search by name. Empty query returns all."""
        foods = Food.objects.all()
        query = (query or "").strip()
        if query:
            foods = foods.filter(name__icontains=query)
        return foods

    def get(self, food_id):
        return Food.objects.filter(pk=food_id).first()


class TargetRepository:
    def latest_for(self, user):
        return NutritionalTarget.objects.filter(user=user).first()

    def save_if_changed(self, user, targets):
        latest = self.latest_for(user)
        if latest and (latest.daily_calories == targets.calories
                       and latest.protein_grams == targets.protein_g
                       and latest.carbohydrate_grams == targets.carbs_g
                       and latest.fat_grams == targets.fat_g):
            return None
        return NutritionalTarget.objects.create(
            user=user, daily_calories=targets.calories,
            protein_grams=targets.protein_g,
            carbohydrate_grams=targets.carbs_g, fat_grams=targets.fat_g,
        )