from __future__ import annotations

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from apps.accounts.models import UserRole
from apps.training.models import (
    Training,
    TrainingEnrollment,
    TrainingModule,
    TrainingModuleCompletion,
    TrainingStatus,
)


def _ensure_gestao_user(user):
    if user.role == UserRole.USER_FINAL:
        raise PermissionDenied("Usuarios finais nao podem gerenciar treinamentos.")


def _generate_unique_slug(title: str, instance: Training | None = None) -> str:
    base_slug = slugify(title) or "treinamento"
    slug = base_slug
    counter = 1
    queryset = Training.objects.all()
    if instance and instance.pk:
        queryset = queryset.exclude(pk=instance.pk)
    while queryset.filter(slug=slug).exists():
        counter += 1
        slug = f"{base_slug}-{counter}"
    return slug


@transaction.atomic
def create_training(
    *,
    title: str,
    description: str = "",
    sector=None,
    folder=None,
    estimated_duration_minutes: int = 0,
    access_groups=None,
    created_by,
) -> Training:
    _ensure_gestao_user(created_by)
    training = Training.objects.create(
        title=title,
        slug=_generate_unique_slug(title),
        description=description,
        sector=sector,
        folder=folder,
        estimated_duration_minutes=estimated_duration_minutes,
        created_by=created_by,
        updated_by=created_by,
    )
    if access_groups is not None:
        training.access_groups.set(access_groups)
    return training


@transaction.atomic
def update_training_draft(
    *,
    training: Training,
    title: str,
    description: str,
    folder,
    estimated_duration_minutes: int,
    access_groups=None,
    updated_by,
) -> Training:
    _ensure_gestao_user(updated_by)
    if training.status == TrainingStatus.PUBLISHED:
        raise ValidationError("Treinamentos publicados nao podem ser editados. Despublique antes.")
    training.title = title
    training.slug = _generate_unique_slug(title, instance=training)
    training.description = description
    training.folder = folder
    training.estimated_duration_minutes = estimated_duration_minutes
    training.updated_by = updated_by
    training.save()
    if access_groups is not None:
        training.access_groups.set(access_groups)
    return training


@transaction.atomic
def replace_training_modules(*, training: Training, modules_data: list[dict]) -> list[TrainingModule]:
    if training.status == TrainingStatus.PUBLISHED:
        raise ValidationError("Nao e possivel alterar modulos de um treinamento publicado.")
    training.modules.all().delete()
    created = []
    for index, data in enumerate(modules_data):
        module = TrainingModule.objects.create(
            training=training,
            title=data["title"],
            content_type=data["content_type"],
            content=data["content"],
            sort_order=index,
        )
        created.append(module)
    return created


@transaction.atomic
def publish_training(*, training: Training, published_by) -> Training:
    _ensure_gestao_user(published_by)
    if training.status == TrainingStatus.PUBLISHED:
        raise ValidationError("Treinamento ja esta publicado.")
    if not training.modules.exists():
        raise ValidationError("Adicione pelo menos um modulo antes de publicar.")
    training.status = TrainingStatus.PUBLISHED
    training.updated_by = published_by
    training.save(update_fields=["status", "updated_by", "updated_at"])
    return training


@transaction.atomic
def unpublish_training(*, training: Training, unpublished_by) -> Training:
    _ensure_gestao_user(unpublished_by)
    if training.status != TrainingStatus.PUBLISHED:
        raise ValidationError("Treinamento nao esta publicado.")
    training.status = TrainingStatus.DRAFT
    training.updated_by = unpublished_by
    training.save(update_fields=["status", "updated_by", "updated_at"])
    return training


@transaction.atomic
def enroll_user(*, training: Training, user) -> TrainingEnrollment:
    enrollment, _ = TrainingEnrollment.objects.get_or_create(
        training=training,
        user=user,
    )
    return enrollment


@transaction.atomic
def mark_module_complete(*, enrollment: TrainingEnrollment, module: TrainingModule) -> bool:
    if module.training_id != enrollment.training_id:
        raise ValidationError("Modulo nao pertence a este treinamento.")
    _, created = TrainingModuleCompletion.objects.get_or_create(
        enrollment=enrollment,
        module=module,
    )
    if created:
        total = enrollment.training.modules.count()
        completed = enrollment.completions.count()
        progress = int((completed / total) * 100) if total else 0
        enrollment.progress_percent = progress
        if progress >= 100:
            enrollment.completed_at = timezone.now()
        enrollment.save(update_fields=["progress_percent", "completed_at", "updated_at"])
    return created
