"""Turns her accounts Profile into our BodyMetrics.

It reads attributes only (duck typing) and imports nothing from accounts,
so a change inside accounts cannot break the calculator."""
from .domain import ActivityLevel, BodyMetrics, Goal, Sex

DEFAULT_WEEKLY_RATE = 0.5


class ProfileNotReady(ValueError):
    """The profile cannot be turned into calculator input yet."""


_SEX = {"M": Sex.MALE, "F": Sex.FEMALE}
_ACTIVITY = {
    "sedentary": ActivityLevel.SEDENTARY,
    "light": ActivityLevel.LIGHT,
    "moderate": ActivityLevel.MODERATE,
    "active": ActivityLevel.ACTIVE,
    "extra": ActivityLevel.VERY_ACTIVE,
}
_GOAL = {g.value: g for g in Goal}


def metrics_from_profile(profile) -> BodyMetrics:
    if not (profile.age and profile.height_cm and profile.weight_kg):
        raise ProfileNotReady("Complete your age, height and weight first.")
    sex = _SEX.get(profile.sex)
    if sex is None:
        raise ProfileNotReady(
            "The calorie formulas need Male or Female in your profile."
        )
    rate = profile.target_rate
    return BodyMetrics(
        age=int(profile.age),
        sex=sex,
        height_cm=float(profile.height_cm),
        weight_kg=float(profile.weight_kg),
        activity=_ACTIVITY[profile.activity_level],
        goal=_GOAL[profile.goal],
        weekly_rate_kg=float(rate) if rate is not None else DEFAULT_WEEKLY_RATE,
    )