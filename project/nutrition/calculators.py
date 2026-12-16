"""BMR strategies (Strategy pattern) and the target calculator."""
from abc import ABC, abstractmethod

from .domain import (
    ACTIVITY_MULTIPLIERS, KCAL_PER_KG, MAX_DAILY_DEFICIT, MAX_DAILY_SURPLUS,
    MIN_CALORIES, BodyMetrics, Goal, Sex, Targets,
)

PROTEIN_G_PER_KG = {Goal.LOSE: 2.0, Goal.MAINTAIN: 1.6, Goal.GAIN: 1.8}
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


class TargetCalculator:
    """Depends on the BMRStrategy abstraction, not on a formula."""

    def __init__(self, bmr_strategy: BMRStrategy):
        self.bmr_strategy = bmr_strategy

    def calculate(self, m: BodyMetrics) -> Targets:
        bmr = self.bmr_strategy.bmr(m)
        tdee = bmr * ACTIVITY_MULTIPLIERS[m.activity]
        notes = []

        daily_change = m.weekly_rate_kg * KCAL_PER_KG / 7
        if m.goal == Goal.LOSE:
            if daily_change > MAX_DAILY_DEFICIT:
                daily_change = MAX_DAILY_DEFICIT
                notes.append("Deficit limited to a safe maximum.")
            calories = tdee - daily_change
        elif m.goal == Goal.GAIN:
            if daily_change > MAX_DAILY_SURPLUS:
                daily_change = MAX_DAILY_SURPLUS
                notes.append("Surplus limited to a safe maximum.")
            calories = tdee + daily_change
        else:
            calories = tdee

        floor = MIN_CALORIES[m.sex]
        if calories < floor:
            calories = floor
            notes.append(f"Calories raised to the minimum safe level of {floor} kcal.")

        protein = round(m.weight_kg * PROTEIN_G_PER_KG[m.goal])
        fat = round(calories * FAT_SHARE_OF_CALORIES / 9)
        carbs = max(0, round((calories - protein * 4 - fat * 9) / 4))

        return Targets(
            calories=round(calories), protein_g=protein, carbs_g=carbs, fat_g=fat,
            bmr=round(bmr), tdee=round(tdee), notes=tuple(notes),
        )