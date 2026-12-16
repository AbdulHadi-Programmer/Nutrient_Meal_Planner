from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from accounts.models import Profile

from .adapters import metrics_from_profile
from .factories import build_calculator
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