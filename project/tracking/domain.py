"""Pure progress logic. No Django imports, so it can be tested without a
database or a web request (same idea as nutrition/domain.py)."""
from dataclasses import dataclass, field
from datetime import date as date_type
from decimal import ROUND_HALF_UP, Decimal

ZERO = Decimal("0")

# PENDING SUPERVISOR APPROVAL: the "on track" band around the target.
UNDER_RATIO = Decimal("0.90")
OVER_RATIO = Decimal("1.10")

NUTRIENTS = (
    ("calories", "Calories", "kcal"),
    ("protein", "Protein", "g"),
    ("carbohydrates", "Carbohydrates", "g"),
    ("fat", "Fat", "g"),
)


def _dec(value):
    return ZERO if value is None else Decimal(str(value))


@dataclass(frozen=True)
class NutrientTotals:
    calories: Decimal = ZERO
    protein: Decimal = ZERO
    carbohydrates: Decimal = ZERO
    fat: Decimal = ZERO

    @classmethod
    def from_mapping(cls, data):
        data = data or {}
        return cls(*(_dec(data.get(key)) for key, _, _ in NUTRIENTS))


@dataclass(frozen=True)
class DailyTargets:
    calories: Decimal
    protein: Decimal
    carbohydrates: Decimal
    fat: Decimal


@dataclass(frozen=True)
class NutrientProgress:
    key: str
    label: str
    unit: str
    consumed: Decimal
    target: Decimal = None  # None means no target is available

    @property
    def has_target(self):
        return self.target is not None and self.target > 0

    @property
    def remaining(self):
        """target - consumed. Negative when the user went over."""
        return self.target - self.consumed if self.has_target else None

    @property
    def over_by(self):
        if self.has_target and self.consumed > self.target:
            return self.consumed - self.target
        return ZERO

    @property
    def percent(self):
        """Real percentage of the target (can be above 100)."""
        if not self.has_target:
            return None
        pct = self.consumed * 100 / self.target
        return int(pct.quantize(Decimal("1"), rounding=ROUND_HALF_UP))

    @property
    def bar_percent(self):
        """Width for the progress bar, capped at 100."""
        return 0 if self.percent is None else min(self.percent, 100)

    @property
    def status(self):
        if not self.has_target:
            return "no_target"
        ratio = self.consumed / self.target
        if ratio < UNDER_RATIO:
            return "under"
        if ratio > OVER_RATIO:
            return "over"
        return "on_track"


def build_progress(totals: NutrientTotals, targets: DailyTargets = None):
    return [
        NutrientProgress(
            key=key, label=label, unit=unit,
            consumed=getattr(totals, key),
            target=None if targets is None else _dec(getattr(targets, key)),
        )
        for key, label, unit in NUTRIENTS
    ]


@dataclass
class DailyProgress:
    day: date_type
    totals: NutrientTotals
    items: list
    entry_count: int = 0
    has_target: bool = False
    day_complete: bool = False  # True for days before today
    alerts: list = field(default_factory=list)
