from django.conf import settings
from django.db import models


class Profile(models.Model):
    """Personal fitness profile linked one-to-one with the auth User."""

    class Sex(models.TextChoices):
        MALE = 'M', 'Male'
        FEMALE = 'F', 'Female'
        OTHER = 'O', 'Other'

    class ActivityLevel(models.TextChoices):
        SEDENTARY = 'sedentary', 'Sedentary (little or no exercise)'
        LIGHT = 'light', 'Lightly active (1–3 days/week)'
        MODERATE = 'moderate', 'Moderately active (3–5 days/week)'
        ACTIVE = 'active', 'Very active (6–7 days/week)'
        EXTRA = 'extra', 'Extra active (physical job / training)'

    class Goal(models.TextChoices):
        LOSE = 'lose', 'Lose weight'
        MAINTAIN = 'maintain', 'Maintain weight'
        GAIN = 'gain', 'Gain weight'

    class DietaryPreference(models.TextChoices):
        NONE = 'none', 'No preference'
        VEGETARIAN = 'vegetarian', 'Vegetarian'
        VEGAN = 'vegan', 'Vegan'
        HALAL = 'halal', 'Halal'
        GLUTEN_FREE = 'gluten_free', 'Gluten-free'

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile',
    )
    age = models.PositiveIntegerField(null=True, blank=True)
    sex = models.CharField(
        max_length=1,
        choices=Sex.choices,
        blank=True,
        default='',
    )
    height_cm = models.DecimalField(
        max_digits=5,
        decimal_places=1,
        null=True,
        blank=True,
        help_text='Height in centimetres',
    )
    weight_kg = models.DecimalField(
        max_digits=5,
        decimal_places=1,
        null=True,
        blank=True,
        help_text='Weight in kilograms',
    )
    activity_level = models.CharField(
        max_length=20,
        choices=ActivityLevel.choices,
        default=ActivityLevel.SEDENTARY,
    )
    goal = models.CharField(
        max_length=20,
        choices=Goal.choices,
        default=Goal.MAINTAIN,
    )
    target_rate = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Target kg change per week (e.g. 0.5)',
    )
    dietary_preference = models.CharField(
        max_length=20,
        choices=DietaryPreference.choices,
        default=DietaryPreference.NONE,
    )
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'Profile({self.user.username})'

    @property
    def is_complete(self):
        return all([
            self.age,
            self.sex,
            self.height_cm,
            self.weight_kg,
            self.activity_level,
            self.goal,
        ])
