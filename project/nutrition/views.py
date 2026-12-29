from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import redirect, render

from accounts.models import Profile

from .adapters import metrics_from_profile
from .factories import build_calculator
from .services import FoodService, TargetService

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


def home_view(request):
    """Public start page. Logged-in users go straight to their dashboard."""
    if request.user.is_authenticated:
        return redirect("dashboard")
    return render(request, "nutrition/home.html")


@login_required
def food_search_view(request):
    """FR-23: search foods by name."""
    query = request.GET.get("q", "").strip()
    foods = FoodService().search(query)
    return render(request, "nutrition/food_list.html", {
        "foods": foods[:100], "query": query, "total": foods.count(),
    })


@login_required
def food_detail_view(request, food_id):
    """FR-24: nutrients of one food, scaled to the quantity the user enters."""
    service = FoodService()
    food = service.get_food(food_id)
    if food is None:
        raise Http404("Food not found")

    raw = request.GET.get("quantity", "").strip()
    quantity_value = raw or format(food.serving_size.normalize(), "f")
    error, quantity, scaled = None, None, None
    try:
        quantity, scaled = service.nutrition_for(food, quantity_value)
    except ValueError as exc:
        error = str(exc)

    return render(request, "nutrition/food_detail.html", {
        "food": food, "quantity_value": quantity_value,
        "quantity": quantity, "scaled": scaled, "error": error,
    })