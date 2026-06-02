from django.apps import apps
from django.db.models.signals import post_migrate
from django.dispatch import receiver

from apps.accounts.bootstrap import ensure_administrator_user


@receiver(post_migrate)
def bootstrap_administrator_user(sender, **kwargs):
    if sender.label != "accounts":
        return
    UserModel = apps.get_model("accounts", "User")
    if UserModel is None:
        return
    ensure_administrator_user()
