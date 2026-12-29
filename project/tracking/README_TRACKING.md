# tracking app (Member 4: Food Logging & Progress Tracking)

Records what the user ACTUALLY ate and compares it with the daily targets.
A meal plan is only a suggestion; it never creates a FoodLog by itself.

## Layers (same style as `nutrition/`)
| File | Layer | Job |
|---|---|---|
| `views.py`, `forms.py`, `templates/` | Presentation | Read request, call the service, render |
| `services.py` | Application | `TrackingService`: log, edit, delete, daily progress, history |
| `domain.py`, `observers.py` | Domain | Pure progress maths and over/under alerts (Observer pattern) |
| `repositories.py` | Data access | Every FoodLog query, always filtered by user |
| `models.py` | Model | `FoodLog` |

## What it reuses from other members (nothing is copied)
- `nutrition.models.Food` and `Food.nutrition_for(quantity)` for the calculation.
- `nutrition.repositories.TargetRepository.latest_for(user)` for daily targets.
- `nutrition.repositories.FoodRepository` for the food dropdown.
- `accounts/base.html`, `style.css`, and the `profile` / `login` URL names.

## Decisions PENDING supervisor approval (not in any SRS I have seen)
1. Snapshot: FoodLog stores calories/protein/carbs/fat at save time so editing a Food later does not change history.
2. `Food` is PROTECTED: a food that has been logged cannot be deleted by admin.
3. "On track" band is 90% to 110% of target (`UNDER_RATIO` / `OVER_RATIO` in `domain.py`).
4. Under-target alerts only for finished days (before today); over-target alerts any time.
5. Progress always compares with the user's LATEST target, even for past dates.
6. Future dates: up to 1 day ahead is allowed because `TIME_ZONE` is UTC (users east of UTC would otherwise be rejected late at night).
7. No meal-type field (breakfast/lunch/...) because no requirement was available.

## Requirement mapping (FR-38 to FR-45)
NOT DONE. The official SRS wording was not provided. Fill this table from the SRS:
| FR | SRS wording | Implemented by | Test |
|---|---|---|---|
| FR-38 | ? | ? | ? |
| ... | | | |

## Disclaimer
Nutrition values are estimates from the food database. Not medical advice.
