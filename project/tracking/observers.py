"""Observer pattern: each observer looks at a DailyProgress and returns
alert messages. TrackingService calls every registered observer, so a new
kind of alert is a new class and needs no change to existing code (Open/Closed)."""


class ProgressObserver:
    def update(self, progress):
        """Return a list of alert strings (possibly empty)."""
        raise NotImplementedError


class OverTargetObserver(ProgressObserver):
    def update(self, progress):
        return [
            f"{item.label}: {item.over_by:.0f} {item.unit} over your daily target."
            for item in progress.items if item.status == "over"
        ]


class UnderTargetObserver(ProgressObserver):
    """Only for finished days. Being under target at breakfast is normal."""

    def update(self, progress):
        if not progress.day_complete or progress.entry_count == 0:
            return []
        return [
            f"{item.label}: only {item.percent}% of your daily target was logged."
            for item in progress.items if item.status == "under"
        ]


DEFAULT_OBSERVERS = (OverTargetObserver, UnderTargetObserver)
