"""Data access layer for tracking. Every FoodLog query lives here, and every
query is filtered by user, so one user can never see another user's logs."""
from django.db.models import Count, Sum

from .models import FoodLog

_SUMS = dict(
    calories=Sum("calories"),
    protein=Sum("protein"),
    carbohydrates=Sum("carbohydrates"),
    fat=Sum("fat"),
)


class LogRepository:
    def _base(self, user):
        return FoodLog.objects.filter(user=user).select_related("food")

    def for_day(self, user, day):
        return self._base(user).filter(date=day).order_by("created_at", "pk")

    def get_owned(self, user, pk):
        """Raises FoodLog.DoesNotExist if the row is missing OR not the user's."""
        return self._base(user).get(pk=pk)

    def totals_for_day(self, user, day):
        """Returns a dict: calories, protein, carbohydrates, fat, entries."""
        return FoodLog.objects.filter(user=user, date=day).aggregate(
            entries=Count("pk"), **_SUMS)

    def daily_totals(self, user, start, end):
        """One dict per logged day between start and end (inclusive), newest first."""
        return list(
            FoodLog.objects.filter(user=user, date__gte=start, date__lte=end)
            .values("date").annotate(entries=Count("pk"), **_SUMS)
            .order_by("-date")
        )

    def save(self, log):
        log.save()
        return log

    def delete(self, log):
        log.delete()
