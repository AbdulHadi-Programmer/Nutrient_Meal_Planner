from django.urls import path

from . import views

app_name = "tracking"

urlpatterns = [
    path("", views.food_diary, name="food_diary"),
    path("add/", views.add_food_log, name="add_food_log"),
    path("<int:pk>/edit/", views.edit_food_log, name="edit_food_log"),
    path("<int:pk>/delete/", views.delete_food_log, name="delete_food_log"),
    path("progress/", views.progress_dashboard, name="progress_dashboard"),
]
