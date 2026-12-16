"""Application layer. Views call this; it never touches the database."""
from .domain import BodyMetrics, Targets
from .factories import build_calculator


class TargetService:
    def __init__(self, calculator=None):
        self.calculator = calculator or build_calculator()

    def calculate_targets(self, metrics: BodyMetrics) -> Targets:
        return self.calculator.calculate(metrics)