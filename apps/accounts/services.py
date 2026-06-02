from django.contrib.auth import get_user_model

from apps.accounts.models import UserRole

User = get_user_model()


def sync_staff_flags(user):
    user.is_staff = user.role == UserRole.ADMINISTRATOR or user.is_superuser
    return user


def create_user(**validated_data):
    password = validated_data.pop("password", None)
    user = User(**validated_data)
    sync_staff_flags(user)
    if password:
        user.set_password(password)
    else:
        user.set_unusable_password()
    user.save()
    return user
