"""Pure logic tests: no database, no web request."""
from decimal import Decimal as D

from django.test import SimpleTestCase

from tracking.domain import (DailyProgress, DailyTargets, NutrientTotals,
                             build_progress)
from tracking.observers import OverTargetObserver, UnderTargetObserver
import datetime

TARGETS = DailyTargets(D("2000"), D("100"), D("250"), D("65"))


def items(cal, pro=0, carb=0, fat=0, targets=TARGETS):
    totals = NutrientTotals(D(cal), D(pro), D(carb), D(fat))
    return build_progress(totals, targets)


class ProgressTests(SimpleTestCase):
    def test_remaining_and_percent(self):
        cal = items(1200)[0]
        self.assertEqual(cal.remaining, D("800"))
        self.assertEqual(cal.percent, 60)
        self.assertEqual(cal.bar_percent, 60)
        self.assertEqual(cal.status, "under")

    def test_over_target_is_capped_for_bar_but_not_percent(self):
        cal = items(2500)[0]
        self.assertEqual(cal.remaining, D("-500"))
        self.assertEqual(cal.over_by, D("500"))
        self.assertEqual(cal.percent, 125)
        self.assertEqual(cal.bar_percent, 100)
        self.assertEqual(cal.status, "over")

    def test_on_track_band(self):
        self.assertEqual(items(1900)[0].status, "on_track")
        self.assertEqual(items(2100)[0].status, "on_track")

    def test_missing_targets(self):
        cal = items(500, targets=None)[0]
        self.assertFalse(cal.has_target)
        self.assertIsNone(cal.remaining)
        self.assertIsNone(cal.percent)
        self.assertEqual(cal.bar_percent, 0)
        self.assertEqual(cal.status, "no_target")

    def test_zero_target_does_not_divide_by_zero(self):
        zero = DailyTargets(D("0"), D("0"), D("0"), D("0"))
        self.assertEqual(items(100, targets=zero)[0].status, "no_target")

    def test_empty_day_totals(self):
        totals = NutrientTotals.from_mapping({"calories": None, "protein": None})
        self.assertEqual(totals.calories, D("0"))


class ObserverTests(SimpleTestCase):
    def make(self, cal, complete, count=1):
        return DailyProgress(day=datetime.date(2026, 1, 1),
                             totals=NutrientTotals(D(cal)), items=items(cal),
                             entry_count=count, has_target=True, day_complete=complete)

    def test_over_alert(self):
        alerts = OverTargetObserver().update(self.make(2500, False))
        self.assertEqual(len(alerts), 1)
        self.assertIn("Calories", alerts[0])

    def test_under_alert_only_for_finished_days(self):
        self.assertEqual(UnderTargetObserver().update(self.make(500, False)), [])
        self.assertTrue(UnderTargetObserver().update(self.make(500, True)))

    def test_no_under_alert_for_empty_day(self):
        self.assertEqual(UnderTargetObserver().update(self.make(0, True, count=0)), [])
