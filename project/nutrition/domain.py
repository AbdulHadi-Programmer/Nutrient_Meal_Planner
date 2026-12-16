"""Pure domain objects for the nutrition app. No Django imports here,
so everything in this app can be tested without a web request or database."""
from dataclasses import dataclass
from enum import Enum


class Sex(str, Enum):
    MALE = "male"
    FEMALE = "female"


class Goal(str, Enum):
    LOSE = "lose"
    MAINTAIN = "maintain"
    GAIN = "gain"


class ActivityLevel(str, Enum):
    SEDENTARY = "sedentary"
    LIGHT = "light"
    MODERATE = "moderate"
    ACTIVE = "active"
    VERY_ACTIVE = "very_active"


ACTIVITY_MULTIPLIERS = {
    ActivityLevel.SEDENTARY: 1.2,
    ActivityLevel.LIGHT: 1.375,
    ActivityLevel.MODERATE: 1.55,
    ActivityLevel.ACTIVE: 1.725,
    ActivityLevel.VERY_ACTIVE: 1.9,
}

# Safety limits (enforced in the domain layer, per the project spec)
MIN_CALORIES = {Sex.MALE: 1500, Sex.FEMALE: 1200}
MAX_DAILY_DEFICIT = 1000
MAX_DAILY_SURPLUS = 500
MAX_WEEKLY_RATE_KG = 1.0
KCAL_PER_KG = 7700


@dataclass(frozen=True)
class BodyMetrics:
    """Everything the calculator needs. The accounts app converts its
    Profile model into this object, so nutrition never imports accounts."""
    age: int
    sex: Sex
    height_cm: float
    weight_kg: float
    activity: ActivityLevel
    goal: Goal
    weekly_rate_kg: float = 0.5  # target change in kg per week

    def __post_init__(self):
        if not 15 <= self.age <= 90:
            raise ValueError("age must be between 15 and 90")
        if not 120 <= self.height_cm <= 230:
            raise ValueError("height must be between 120 and 230 cm")
        if not 35 <= self.weight_kg <= 250:
            raise ValueError("weight must be between 35 and 250 kg")
        if not 0 <= self.weekly_rate_kg <= MAX_WEEKLY_RATE_KG:
            raise ValueError("weekly rate must be between 0 and 1 kg")


@dataclass(frozen=True)
class Targets:
    calories: int
    protein_g: int
    carbs_g: int
    fat_g: int
    bmr: int
    tdee: int
    notes: tuple = ()  # safety messages shown to the user

    @property
    def _macro_kcal(self):
        return self.protein_g * 4 + self.carbs_g * 4 + self.fat_g * 9 or 1

    @property
    def protein_pct(self):
        return round(self.protein_g * 4 * 100 / self._macro_kcal)

    @property
    def carbs_pct(self):
        return round(self.carbs_g * 4 * 100 / self._macro_kcal)

    @property
    def fat_pct(self):
        return 100 - self.protein_pct - self.carbs_pct