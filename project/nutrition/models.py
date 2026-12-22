from decimal import ROUND_HALF_UP, Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models

NUTRIENT = dict(max_digits=7, decimal_places=2,
                validators=[MinValueValidator(Decimal("0"))])


class Food(models.Model):
    """One food. ALL nutrient values are per ONE serving (serving_size serving_unit).
    Calories are kcal; protein, carbohydrates and fat are grams."""

    class Category(models.TextChoices):
        GRAINS = "grains", "Grains and bread"
        PROTEIN = "protein", "Meat, fish and eggs"
        LEGUMES = "legumes", "Lentils and beans"
        DAIRY = "dairy", "Dairy"
        FRUIT = "fruit", "Fruit"
        VEGETABLES = "vegetables", "Vegetables"
        NUTS = "nuts", "Nuts and seeds"
        FATS = "fats", "Oils and fats"
        BEVERAGES = "beverages", "Beverages"
        OTHER = "other", "Other"

    class ServingUnit(models.TextChoices):
        GRAM = "g", "grams"
        ML = "ml", "millilitres"
        PIECE = "piece", "piece"

    food_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=120, unique=True)
    category = models.CharField(max_length=20, choices=Category.choices,
                                default=Category.OTHER)
    serving_size = models.DecimalField(
        max_digits=7, decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
        help_text="Amount that the nutrient values below refer to, e.g. 100",
    )
    serving_unit = models.CharField(max_length=10, choices=ServingUnit.choices,
                                    default=ServingUnit.GRAM)
    calories = models.DecimalField(**NUTRIENT, help_text="kcal per serving")
    protein = models.DecimalField(**NUTRIENT, help_text="grams per serving")
    carbohydrates = models.DecimalField(**NUTRIENT, help_text="grams per serving")
    fat = models.DecimalField(**NUTRIENT, help_text="grams per serving")

    # Dietary tags so the planner can respect a user's preference.
    # False means "not confirmed", so the planner will not offer it.
    is_vegetarian = models.BooleanField(default=False)
    is_vegan = models.BooleanField(default=False)
    is_halal = models.BooleanField(default=False)
    is_gluten_free = models.BooleanField(default=False)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.serving_size:g} {self.serving_unit})"

    def clean(self):
        """FR-28: validate food information before saving."""
        errors = {}
        if self.name:
            self.name = self.name.strip()
            clash = Food.objects.filter(name__iexact=self.name).exclude(pk=self.pk)
            if clash.exists():
                errors["name"] = "A food with this name already exists."
        if self.is_vegan:
            self.is_vegetarian = True  # vegan food is always vegetarian

        values = (self.serving_size, self.calories, self.protein,
                  self.carbohydrates, self.fat)
        if None not in values:
            size, cal, pro, carb, fat = (Decimal(str(v)) for v in values)
        if None not in values and size > 0:
            if self.serving_unit in (self.ServingUnit.GRAM, self.ServingUnit.ML):
                if cal > size * 9:
                    errors["calories"] = ("A serving cannot have more than "
                                          "9 kcal per gram or millilitre.")
            if self.serving_unit == self.ServingUnit.GRAM:
                if pro + carb + fat > size:
                    errors["fat"] = ("Protein, carbohydrates and fat together "
                                     "cannot weigh more than the serving.")
        if errors:
            raise ValidationError(errors)

    def nutrition_for(self, quantity):
        """Nutrients for `quantity` (in this food's serving_unit).
        value x (quantity / serving_size). Used by planner and tracking."""
        quantity = Decimal(str(quantity))
        if quantity <= 0:
            raise ValueError("quantity must be greater than zero")
        factor = quantity / Decimal(str(self.serving_size))
        cent = Decimal("0.01")

        def scale(v):
            return (Decimal(str(v)) * factor).quantize(cent, rounding=ROUND_HALF_UP)

        return {"calories": scale(self.calories), "protein": scale(self.protein),
                "carbohydrates": scale(self.carbohydrates), "fat": scale(self.fat)}


class NutritionalTarget(models.Model):
    """A saved snapshot of a user's targets. The newest row is the current one."""

    target_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name="nutritional_targets")
    calculated_date = models.DateField(auto_now_add=True)
    daily_calories = models.DecimalField(max_digits=7, decimal_places=2)
    protein_grams = models.DecimalField(max_digits=7, decimal_places=2)
    carbohydrate_grams = models.DecimalField(max_digits=7, decimal_places=2)
    fat_grams = models.DecimalField(max_digits=7, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-target_id"]

    def __str__(self):
        return f"{self.user} {self.calculated_date}: {self.daily_calories} kcal"