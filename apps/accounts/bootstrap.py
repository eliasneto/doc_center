import logging
import os

from django.contrib.auth import get_user_model
from django.db.models import Q

from apps.accounts.models import UserRole
from apps.accounts.services import sync_staff_flags

logger = logging.getLogger(__name__)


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

    password = os.getenv("DOCCONTROL_ADMIN_PASSWORD")
    if not password:
        logger.warning(
            "DOCCONTROL_ADMIN_PASSWORD nao definida - administrador padrao nao foi criado."
        )
        return None, False

    username = os.getenv("DOCCONTROL_ADMIN_USERNAME", "admin")
    email = os.getenv("DOCCONTROL_ADMIN_EMAIL", "admin@doccontrol.local")
    full_name = os.getenv("DOCCONTROL_ADMIN_FULL_NAME", "Administrador DocControl")

    user = UserModel(
        username=_find_available_username(UserModel, username),
        email=_find_available_email(UserModel, email),
        full_name=full_name,
        role=UserRole.ADMINISTRATOR,
        is_active=True,
        is_superuser=True,
    )
    sync_staff_flags(user)
    user.set_password(password)
    user.save()
    return user, True
