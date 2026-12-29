from django.urls import path

from . import views

urlpatterns = [
    path("", views.targets_view, name="targets"),
    path("foods/", views.food_search_view, name="food_search"),
    path("foods/<int:food_id>/", views.food_detail_view, name="food_detail"),
]