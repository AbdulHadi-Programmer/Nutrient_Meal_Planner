from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from accounts.models import Profile

from .adapters import metrics_from_profile
from .factories import build_calculator
from .repositories import FoodRepository
from .services import TargetService

FORMULAS = {"mifflin": "Mifflin-St Jeor", "harris": "Harris-Benedict"}


@login_required
def targets_view(request):
    # Only the logged-in user's own profile is ever read (ownership rule).
    profile, _ = Profile.objects.get_or_create(user=request.user)
    formula = request.GET.get("formula", "mifflin")
    if formula not in FORMULAS:
        formula = "mifflin"

    targets, problem = None, None
    if not profile.is_complete:
        problem = "Your profile is missing some details."
    else:
        try:
            metrics = metrics_from_profile(profile)
            service = TargetService(build_calculator(formula))
            targets = service.calculate_targets(metrics)
        except ValueError as exc:  # ProfileNotReady or out-of-range input
            problem = str(exc)

    return render(request, "nutrition/targets.html", {
        "profile": profile,
        "targets": targets,
        "problem": problem,
        "formula": formula,
        "formulas": FORMULAS,
    })


@login_required
def food_list_view(request):
    """FR-23: search foods by name. An empty search shows every food."""
    query = request.GET.get("q", "").strip()
    return render(request, "nutrition/food_list.html", {
        "foods": FoodRepository().search(query),
        "query": query,
    })


@login_required
def food_detail_view(request, food_id):
    """FR-24: nutritional details of one food."""
    food = get_object_or_404(FoodRepository().all(), pk=food_id)
    return render(request, "nutrition/food_detail.html", {"food": food})
