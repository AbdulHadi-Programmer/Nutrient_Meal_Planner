from django.contrib import admin

from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = (
        'user',
        'age',
        'sex',
        'height_cm',
        'weight_kg',
        'activity_level',
        'goal',
        'dietary_preference',
        'updated_at',
    )
    list_filter = ('goal', 'activity_level', 'dietary_preference', 'sex')
    search_fields = ('user__username', 'user__email')
