"""Domain model for Member 4: what the user ACTUALLY ate.

A meal plan is a recommendation. A FoodLog row is a fact. Nothing in the
planner creates a FoodLog by itself.

Design notes (pending supervisor approval, see tracking/README_TRACKING.md):
* `food` uses PROTECT so deleting a Food cannot silently erase eating history.
* `quantity` is measured in the food's own `serving_unit` (g, ml or piece),
  exactly as Member 2's `Food.nutrition_for()` expects.
* calories/protein/carbohydrates/fat are a SNAPSHOT taken when the entry is
  saved, so a later admin edit of a Food does not rewrite past days.
"""
from datetime import timedelta
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

# Settings.TIME_ZONE is UTC, so for users east of UTC "tomorrow" can already
# be today. We allow one day ahead instead of wrongly rejecting them.
MAX_FUTURE_DAYS = 1
MAX_QUANTITY = Decimal("10000")


def today():
    return timezone.localdate()


class FoodLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                             related_name="food_logs")
    food = models.ForeignKey("nutrition.Food", on_delete=models.PROTECT,
                             related_name="food_logs")
    quantity = models.DecimalField(
        max_digits=8, decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.01"),
                              message="Quantity must be greater than zero."),
            MaxValueValidator(MAX_QUANTITY,
                              message="Quantity cannot be more than 10000."),
        ],
        help_text="Amount eaten, in the food's own unit (g, ml or pieces).",
    )
    date = models.DateField(default=today)

    # Snapshot of the nutrition eaten (filled automatically in save()).
    calories = models.DecimalField(max_digits=14, decimal_places=2,
                                   default=Decimal("0"), editable=False)
    protein = models.DecimalField(max_digits=14, decimal_places=2,
                                  default=Decimal("0"), editable=False)
    carbohydrates = models.DecimalField(max_digits=14, decimal_places=2,
                                        default=Decimal("0"), editable=False)
    fat = models.DecimalField(max_digits=14, decimal_places=2,
                              default=Decimal("0"), editable=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-created_at", "-pk"]
        indexes = [models.Index(fields=["user", "date"])]

    def __str__(self):
        return f"{self.user} ate {self.quantity:g} {self.food.serving_unit} of {self.food.name} on {self.date}"

    SNAPSHOT_FIELDS = ("calories", "protein", "carbohydrates", "fat")

    def clean(self):
        errors = {}
        if self.quantity is not None and Decimal(str(self.quantity)) <= 0:
            errors["quantity"] = "Quantity must be greater than zero."
        if self.date is not None:
            latest = timezone.localdate() + timedelta(days=MAX_FUTURE_DAYS)
            if self.date > latest:
                errors["date"] = "You cannot log food for a future date."
        if errors:
            raise ValidationError(errors)

    def refresh_nutrition(self):
        """Recalculate the snapshot with Member 2's Food.nutrition_for()."""
        values = self.food.nutrition_for(self.quantity)
        self.calories = values["calories"]
        self.protein = values["protein"]
        self.carbohydrates = values["carbohydrates"]
        self.fat = values["fat"]

    def save(self, *args, **kwargs):
        self.refresh_nutrition()
        update_fields = kwargs.get("update_fields")
        if update_fields is not None:
            kwargs["update_fields"] = set(update_fields) | set(self.SNAPSHOT_FIELDS)
        super().save(*args, **kwargs)
