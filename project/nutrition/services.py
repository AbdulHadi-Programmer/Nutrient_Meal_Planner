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


class FoodService:
    """Application layer for food search and nutrient display (FR-23, FR-24)."""
    MAX_QUANTITY = 10000

    def __init__(self, repository=None):
        self._repository = repository

    @property
    def repository(self):
        if self._repository is None:
            from .repositories import FoodRepository
            self._repository = FoodRepository()
        return self._repository

    def search(self, query):
        return self.repository.search(query)

    def get_food(self, food_id):
        """Returns the food, or None if it does not exist."""
        return self.repository.get(food_id)

    def nutrition_for(self, food, quantity_text):
        """Validates the quantity typed by the user, then scales the nutrients.
        Raises ValueError with a message the user can read."""
        from decimal import Decimal, InvalidOperation
        try:
            quantity = Decimal(str(quantity_text).strip())
        except (InvalidOperation, ValueError):
            raise ValueError("Enter the quantity as a number.")
        if not quantity.is_finite() or quantity <= 0:
            raise ValueError("The quantity must be greater than zero.")
        if quantity > self.MAX_QUANTITY:
            raise ValueError(f"The quantity cannot be more than {self.MAX_QUANTITY}.")
        return quantity, food.nutrition_for(quantity)