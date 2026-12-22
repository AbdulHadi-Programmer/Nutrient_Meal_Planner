"""Business logic layer: BMR strategies (Strategy pattern) and NutritionCalculator.

Method names follow the class diagram: calculateBMR, calculateTDEE,
calculateDailyCalories, calculateMacros (written in Python snake_case)."""
from abc import ABC, abstractmethod

from .domain import (
    ACTIVITY_MULTIPLIERS, KCAL_PER_KG, MAX_DAILY_DEFICIT, MAX_DAILY_SURPLUS,
    MIN_CALORIES, BodyMetrics, Goal, Sex, Targets,
)

# Design rules, pending supervisor approval (see RULES.md)
PROTEIN_G_PER_KG = {Goal.LOSE: 1.8, Goal.MAINTAIN: 1.6, Goal.GAIN: 1.6}
FAT_SHARE_OF_CALORIES = 0.25


class BMRStrategy(ABC):
    name = ""

    @abstractmethod
    def bmr(self, m: BodyMetrics) -> float:
        """Basal metabolic rate in kcal/day."""


class MifflinStJeor(BMRStrategy):
    name = "mifflin"

    def bmr(self, m):
        base = 10 * m.weight_kg + 6.25 * m.height_cm - 5 * m.age
        return base + (5 if m.sex == Sex.MALE else -161)


class HarrisBenedict(BMRStrategy):
    """Revised Harris-Benedict (Roza and Shizgal, 1984)."""
    name = "harris"

    def bmr(self, m):
        if m.sex == Sex.MALE:
            return 88.362 + 13.397 * m.weight_kg + 4.799 * m.height_cm - 5.677 * m.age
        return 447.593 + 9.247 * m.weight_kg + 3.098 * m.height_cm - 4.330 * m.age


class NutritionCalculator:
    """Depends on the BMRStrategy abstraction, not on a formula."""

    def __init__(self, bmr_strategy: BMRStrategy):
        self.bmr_strategy = bmr_strategy

    def calculate_bmr(self, m: BodyMetrics) -> float:
        return self.bmr_strategy.bmr(m)

    def calculate_tdee(self, m: BodyMetrics) -> float:
        return self.calculate_bmr(m) * ACTIVITY_MULTIPLIERS[m.activity]

    def calculate_daily_calories(self, m: BodyMetrics):
        """Returns (calories, notes). Applies the goal and the safety limits."""
        tdee = self.calculate_tdee(m)
        notes = []
        change = m.weekly_rate_kg * KCAL_PER_KG / 7

        if m.goal == Goal.LOSE:
            if change > MAX_DAILY_DEFICIT:
                change = MAX_DAILY_DEFICIT
                notes.append("Deficit limited to a safe maximum.")
            calories = tdee - change
        elif m.goal == Goal.GAIN:
            if change > MAX_DAILY_SURPLUS:
                change = MAX_DAILY_SURPLUS
                notes.append("Surplus limited to a safe maximum.")
            calories = tdee + change
        else:
            calories = tdee

        floor = MIN_CALORIES[m.sex]
        if calories < floor:
            calories = floor
            notes.append(f"Calories raised to the minimum safe level of {floor} kcal.")
        return calories, notes

    def calculate_macros(self, m: BodyMetrics, calories: float):
        """Returns (protein_g, carbs_g, fat_g). Protein by body weight, fat by
        share of calories, carbohydrate fills the remainder."""
        protein = round(m.weight_kg * PROTEIN_G_PER_KG[m.goal])
        fat = round(calories * FAT_SHARE_OF_CALORIES / 9)
        carbs = max(0, round((calories - protein * 4 - fat * 9) / 4))
        return protein, carbs, fat

    def calculate_targets(self, m: BodyMetrics) -> Targets:
        calories, notes = self.calculate_daily_calories(m)
        protein, carbs, fat = self.calculate_macros(m, calories)
        return Targets(
            calories=round(calories), protein_g=protein, carbs_g=carbs, fat_g=fat,
            bmr=round(self.calculate_bmr(m)), tdee=round(self.calculate_tdee(m)),
            notes=tuple(notes),
        )