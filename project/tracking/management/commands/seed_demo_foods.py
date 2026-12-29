"""DEV ONLY: add a few sample foods so the tracking pages can be tested.

    py manage.py seed_demo_foods

It never changes a food that already exists (matched by name). Member 2 owns
the real food database; delete these rows once the real seed data is merged.
"""
from django.core.management.base import BaseCommand

from nutrition.models import Food

# name, category, size, unit, kcal, protein, carbs, fat, vegetarian, halal
DEMO_FOODS = [
    ("Rice (cooked)", "grains", 100, "g", 130, 2.7, 28, 0.3, True, True),
    ("Chicken breast (grilled)", "protein", 100, "g", 165, 31, 0, 3.6, False, True),
    ("Egg (boiled)", "protein", 1, "piece", 78, 6.3, 0.6, 5.3, True, True),
    ("Banana", "fruit", 1, "piece", 105, 1.3, 27, 0.4, True, True),
    ("Whole milk", "dairy", 100, "ml", 61, 3.2, 4.8, 3.3, True, True),
    ("Roti (chapati)", "grains", 1, "piece", 120, 3.1, 18, 3.7, True, True),
    ("Lentils (dal, cooked)", "legumes", 100, "g", 116, 9, 20, 0.4, True, True),
    ("Almonds", "nuts", 28, "g", 164, 6, 6, 14, True, True),
]


class Command(BaseCommand):
    help = "Add sample foods for testing the tracking module (development only)."

    def handle(self, *args, **options):
        created = 0
        for name, cat, size, unit, kcal, pro, carb, fat, veg, halal in DEMO_FOODS:
            _, was_created = Food.objects.get_or_create(
                name=name,
                defaults=dict(category=cat, serving_size=size, serving_unit=unit,
                              calories=kcal, protein=pro, carbohydrates=carb, fat=fat,
                              is_vegetarian=veg, is_halal=halal),
            )
            created += was_created
        self.stdout.write(self.style.SUCCESS(
            f"{created} demo food(s) added, {len(DEMO_FOODS) - created} already existed."))
