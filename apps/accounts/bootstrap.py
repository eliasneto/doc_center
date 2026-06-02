import os

from django.contrib.auth import get_user_model
from django.db.models import Q

from apps.accounts.models import UserRole
from apps.accounts.services import sync_staff_flags

DEFAULT_ADMIN_USERNAME = os.getenv("DOCCONTROL_ADMIN_USERNAME", "admin")
DEFAULT_ADMIN_EMAIL = os.getenv("DOCCONTROL_ADMIN_EMAIL", "admin@doccontrol.local")
DEFAULT_ADMIN_PASSWORD = os.getenv("DOCCONTROL_ADMIN_PASSWORD", "Admin@123456")
DEFAULT_ADMIN_FULL_NAME = os.getenv("DOCCONTROL_ADMIN_FULL_NAME", "Administrador DocControl")


def _find_available_username(UserModel, base_username):
    username = base_username
    counter = 1
    while UserModel.objects.filter(username=username).exists():
        counter += 1
        username = f"{base_username}{counter}"
    return username


def _find_available_email(UserModel, base_email):
    local_part, _, domain = base_email.partition("@")
    email = base_email
    counter = 1
    while UserModel.objects.filter(email=email).exists():
        counter += 1
        email = f"{local_part}{counter}@{domain or 'doccontrol.local'}"
    return email


def ensure_administrator_user():
    UserModel = get_user_model()
    if UserModel.objects.filter(
        Q(role=UserRole.ADMINISTRATOR) | Q(is_superuser=True)
    ).exists():
        return None, False

    user = UserModel(
        username=_find_available_username(UserModel, DEFAULT_ADMIN_USERNAME),
        email=_find_available_email(UserModel, DEFAULT_ADMIN_EMAIL),
        full_name=DEFAULT_ADMIN_FULL_NAME,
        role=UserRole.ADMINISTRATOR,
        is_active=True,
        is_superuser=True,
    )
    sync_staff_flags(user)
    user.set_password(DEFAULT_ADMIN_PASSWORD)
    user.save()
    return user, True
