from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models

from apps.core.models import TimeStampedModel


class UserRole(models.TextChoices):
    USER_FINAL = "usuario_final", "Usuario final"
    OPERATOR = "operador", "Operador"
    ANALYST = "analista", "Analista"
    ADMINISTRATOR = "administrador", "Administrador"


class Sector(TimeStampedModel):
    name = models.CharField(max_length=150, unique=True, verbose_name="Nome")
    description = models.TextField(blank=True, verbose_name="Descricao")
    is_active = models.BooleanField(default=True, verbose_name="Ativo")
    sort_order = models.PositiveIntegerField(default=0, verbose_name="Ordem")

    class Meta:
        verbose_name = "Setor"
        verbose_name_plural = "Setores"
        ordering = ("sort_order", "name")
        indexes = [
            models.Index(fields=("is_active", "sort_order"), name="sector_active_order_idx"),
        ]

    def __str__(self):
        return self.name


class ContentGroup(TimeStampedModel):
    name = models.CharField(max_length=150, unique=True, verbose_name="Nome")
    description = models.TextField(blank=True, verbose_name="Descricao")
    is_active = models.BooleanField(default=True, verbose_name="Ativo")

    class Meta:
        verbose_name = "Grupo de acesso"
        verbose_name_plural = "Grupos de acesso"
        ordering = ("name",)
        indexes = [
            models.Index(fields=("is_active", "name"), name="contentgroup_active_idx"),
        ]

    def __str__(self):
        return self.name


class User(AbstractUser, TimeStampedModel):
    REQUIRED_FIELDS = []

    full_name = models.CharField(max_length=255, blank=True)
    email = models.EmailField(blank=True, default="")
    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.USER_FINAL,
    )
    content_groups = models.ManyToManyField(
        ContentGroup,
        blank=True,
        related_name="members",
        verbose_name="Grupos de acesso",
        help_text="Grupos aos quais este usuario pertence. Define o que ele pode visualizar.",
    )
    sectors = models.ManyToManyField(
        Sector,
        blank=True,
        related_name="members",
        verbose_name="Setores",
        help_text="Setores nos quais este usuario pode criar e editar documentos.",
    )

    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"
        indexes = [
            models.Index(fields=["role", "is_active"]),
        ]

    def clean(self):
        super().clean()
        if self.email:
            self.email = self.email.strip().lower()
        if self.is_superuser and self.role != UserRole.ADMINISTRATOR:
            self.role = UserRole.ADMINISTRATOR
        if self.role == UserRole.ADMINISTRATOR and not self.is_staff:
            self.is_staff = True
        if self.role != UserRole.ADMINISTRATOR and self.is_superuser:
            raise ValidationError("Apenas administradores podem ser superusuarios.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def display_name(self):
        return self.full_name or self.get_full_name() or self.username

    @property
    def is_business_administrator(self):
        return self.role == UserRole.ADMINISTRATOR
