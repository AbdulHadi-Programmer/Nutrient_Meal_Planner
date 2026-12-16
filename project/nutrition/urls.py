from django.urls import path

from . import views

urlpatterns = [
    path("", views.targets_view, name="targets"),
]