"""Whenever a Profile is saved, store a fresh NutritionalTarget (FR-19).
The sender is given as a string, so we never import her accounts code."""
from django.db.models.signals import post_save
from django.dispatch import receiver

from .services import TargetService


@receiver(post_save, sender="accounts.Profile")
def store_target_on_profile_save(sender, instance, **kwargs):
    TargetService().refresh_stored_target(instance.user, instance)
