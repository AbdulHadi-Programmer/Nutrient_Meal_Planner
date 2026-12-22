from django.contrib import admin

from .models import Food, NutritionalTarget


@admin.register(Food)
class FoodAdmin(admin.ModelAdmin):
    """FR-25 to FR-27: staff add, edit and delete foods here.
    Only is_staff users can open the admin (FR-47, FR-49)."""
    list_display = ("name", "category", "serving_size", "serving_unit",
                    "calories", "protein", "carbohydrates", "fat")
    list_filter = ("category", "serving_unit", "is_vegetarian", "is_vegan",
                   "is_halal", "is_gluten_free")
    search_fields = ("name",)
    ordering = ("name",)


@admin.register(NutritionalTarget)
class NutritionalTargetAdmin(admin.ModelAdmin):
    list_display = ("user", "calculated_date", "daily_calories", "protein_grams",
                    "carbohydrate_grams", "fat_grams")
    readonly_fields = ("user", "calculated_date", "daily_calories", "protein_grams",
                       "carbohydrate_grams", "fat_grams", "created_at")