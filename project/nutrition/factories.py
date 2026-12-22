"""Factory: picks the BMR strategy by name and builds the calculator."""
from .calculators import BMRStrategy, HarrisBenedict, MifflinStJeor, NutritionCalculator

_STRATEGIES = {s.name: s for s in (MifflinStJeor, HarrisBenedict)}


def get_bmr_strategy(name: str = "mifflin") -> BMRStrategy:
    try:
        return _STRATEGIES[name]()
    except KeyError:
        raise ValueError(f"Unknown BMR formula: {name}")


def build_calculator(formula: str = "mifflin") -> NutritionCalculator:
    return NutritionCalculator(get_bmr_strategy(formula))