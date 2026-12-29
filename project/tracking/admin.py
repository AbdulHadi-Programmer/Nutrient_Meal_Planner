from django.contrib import admin

from .models import FoodLog


@admin.register(FoodLog)
class FoodLogAdmin(admin.ModelAdmin):
    list_display = ("user", "date", "food", "quantity", "calories", "protein",
                    "carbohydrates", "fat")
    list_filter = ("date",)
    search_fields = ("user__username", "food__name")
    readonly_fields = ("calories", "protein", "carbohydrates", "fat",
                       "created_at", "updated_at")
