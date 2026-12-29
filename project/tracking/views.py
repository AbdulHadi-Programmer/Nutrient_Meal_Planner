"""Presentation layer. Views only read the request, call TrackingService and
render a template. Every view needs a logged-in user and only ever touches
that user's own entries."""
from datetime import date as date_type
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import FoodLogForm
from .models import FoodLog
from .services import TrackingService


def _selected_day(request, source="GET"):
    """Read ?date=YYYY-MM-DD. Bad or missing input falls back to today."""
    raw = getattr(request, source).get("date")
    today = timezone.localdate()
    if not raw:
        return today
    try:
        return date_type.fromisoformat(raw)
    except ValueError:
        messages.warning(request, "That date was not valid, so today is shown.")
        return today


def _diary_url(day):
    return f"{reverse('tracking:food_diary')}?date={day.isoformat()}"


def _entry_or_404(service, user, pk):
    try:
        return service.get_entry(user, pk)
    except FoodLog.DoesNotExist:
        raise Http404("No such entry")  # same answer for "missing" and "not yours"


def _add_model_errors(form, exc):
    if hasattr(exc, "error_dict"):
        for field, errors in exc.error_dict.items():
            for error in errors:
                form.add_error(field if field in form.fields else None, error)
    else:
        form.add_error(None, exc)


@login_required
def food_diary(request):
    service = TrackingService()
    day = _selected_day(request)
    return render(request, "tracking/food_diary.html", {
        "day": day,
        "entries": service.entries_for_day(request.user, day),
        "progress": service.daily_progress(request.user, day),
        "prev_day": day - timedelta(days=1),
        "next_day": day + timedelta(days=1),
        "is_today": day == timezone.localdate(),
    })


@login_required
def add_food_log(request):
    service = TrackingService()
    if request.method == "POST":
        form = FoodLogForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            try:
                service.log_food(request.user, data["food"], data["quantity"], data["date"])
            except ValidationError as exc:
                _add_model_errors(form, exc)
            else:
                messages.success(request, "Food added to your diary.")
                return redirect(_diary_url(data["date"]))
    else:
        form = FoodLogForm(initial={"date": _selected_day(request)})
    return render(request, "tracking/add_food_log.html", {"form": form})


@login_required
def edit_food_log(request, pk):
    service = TrackingService()
    entry = _entry_or_404(service, request.user, pk)
    if request.method == "POST":
        form = FoodLogForm(request.POST, instance=entry)
        if form.is_valid():
            data = form.cleaned_data
            try:
                service.update_log(request.user, pk, data["food"], data["quantity"], data["date"])
            except ValidationError as exc:
                _add_model_errors(form, exc)
            else:
                messages.success(request, "Entry updated.")
                return redirect(_diary_url(data["date"]))
    else:
        form = FoodLogForm(instance=entry)
    return render(request, "tracking/edit_food_log.html", {"form": form, "entry": entry})


@login_required
@require_POST
def delete_food_log(request, pk):
    service = TrackingService()
    entry = _entry_or_404(service, request.user, pk)
    day = entry.date
    service.delete_log(request.user, pk)
    messages.success(request, "Entry deleted.")
    return redirect(_diary_url(day))


@login_required
def progress_dashboard(request):
    service = TrackingService()
    day = _selected_day(request)
    return render(request, "tracking/progress_dashboard.html", {
        "day": day,
        "progress": service.daily_progress(request.user, day),
        "history": service.history(request.user, day),
        "prev_day": day - timedelta(days=1),
        "next_day": day + timedelta(days=1),
        "is_today": day == timezone.localdate(),
    })
