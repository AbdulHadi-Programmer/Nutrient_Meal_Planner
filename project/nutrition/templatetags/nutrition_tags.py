"""Lets any template (e.g. her dashboard) show targets without changing her views."""
from django import template

from nutrition.adapters import metrics_from_profile
from nutrition.services import TargetService

register = template.Library()


@register.simple_tag
def daily_targets(profile):
    """Returns Targets, or None if the profile can't be calculated yet."""
    if not profile.is_complete:
        return None
    try:
        return TargetService().calculate_targets(metrics_from_profile(profile))
    except ValueError:
        return None