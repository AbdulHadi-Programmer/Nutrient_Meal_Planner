"""Application layer. Views call this; this calls repositories."""
from datetime import timedelta

from django.utils import timezone

from nutrition.repositories import TargetRepository

from .domain import DailyProgress, DailyTargets, NutrientTotals, build_progress
from .models import FoodLog
from .observers import DEFAULT_OBSERVERS
from .repositories import LogRepository


class TrackingService:
    def __init__(self, repository=None, target_repository=None, observers=None):
        self.repository = repository or LogRepository()
        self.target_repository = target_repository or TargetRepository()
        self.observers = (list(observers) if observers is not None
                          else [cls() for cls in DEFAULT_OBSERVERS])

    # ---- food diary: create / read / update / delete -----------------
    def entries_for_day(self, user, day):
        return self.repository.for_day(user, day)

    def log_food(self, user, food, quantity, day):
        log = FoodLog(user=user, food=food, quantity=quantity, date=day)
        log.full_clean()  # runs the model rules (quantity > 0, date not in future)
        return self.repository.save(log)

    def get_entry(self, user, pk):
        return self.repository.get_owned(user, pk)

    def update_log(self, user, pk, food, quantity, day):
        log = self.repository.get_owned(user, pk)  # ownership check
        log.food, log.quantity, log.date = food, quantity, day
        log.full_clean()
        return self.repository.save(log)

    def delete_log(self, user, pk):
        log = self.repository.get_owned(user, pk)  # ownership check
        self.repository.delete(log)

    # ---- progress ---------------------------------------------------------
    def current_targets(self, user):
        row = self.target_repository.latest_for(user)
        if row is None:
            return None
        return DailyTargets(
            calories=row.daily_calories, protein=row.protein_grams,
            carbohydrates=row.carbohydrate_grams, fat=row.fat_grams,
        )

    def daily_progress(self, user, day):
        raw = self.repository.totals_for_day(user, day)
        totals = NutrientTotals.from_mapping(raw)
        targets = self.current_targets(user)
        progress = DailyProgress(
            day=day, totals=totals, items=build_progress(totals, targets),
            entry_count=raw.get("entries") or 0, has_target=targets is not None,
            day_complete=day < timezone.localdate(),
        )
        for observer in self.observers:
            progress.alerts.extend(observer.update(progress))
        return progress

    def history(self, user, end_day, days=14):
        """Per-day totals for the last `days` days, with a flag per nutrient."""
        start = end_day - timedelta(days=days - 1)
        targets = self.current_targets(user)
        rows = []
        for row in self.repository.daily_totals(user, start, end_day):
            totals = NutrientTotals.from_mapping(row)
            rows.append({
                "day": row["date"], "entries": row["entries"], "totals": totals,
                "items": build_progress(totals, targets),
            })
        return rows
