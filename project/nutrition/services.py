"""Application layer. Views and signals call this."""
from .domain import BodyMetrics, Targets
from .factories import build_calculator


class TargetService:
    def __init__(self, calculator=None, repository=None):
        self.calculator = calculator or build_calculator()
        self._repository = repository

    def calculate_targets(self, metrics: BodyMetrics) -> Targets:
        """Pure calculation. No database, no Django."""
        return self.calculator.calculate_targets(metrics)

    def refresh_stored_target(self, user, profile):
        """FR-19: store a new NutritionalTarget when the profile changes.
        Returns the new row, or None if nothing changed / profile not ready."""
        from .adapters import metrics_from_profile
        if not profile.is_complete:
            return None
        try:
            targets = self.calculate_targets(metrics_from_profile(profile))
        except ValueError:
            return None
        if self._repository is None:
            from .repositories import TargetRepository
            self._repository = TargetRepository()
        return self._repository.save_if_changed(user, targets)