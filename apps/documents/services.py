from __future__ import annotations

import os
from uuid import uuid4

from django.core.files.storage import default_storage
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from apps.accounts.models import UserRole
from apps.accounts.selectors import user_can_write_to_sector
from apps.documents.models import (
    Document,
    DocumentAcceptance,
    DocumentPendingAction,
    DocumentStatus,
    DocumentVersion,
    DocumentWorkflowEvent,
    WorkflowAction,
)
from apps.documents.rich_text import sanitize_html_content


def _ensure_internal_user(user):
    if user.role == UserRole.USER_FINAL:
        raise PermissionDenied("O usuario final nao pode operar documentos internos.")


def _ensure_sector_permission(user, sector):
    """Valida se o usuario tem permissao de criar/editar no setor informado."""
    if not user_can_write_to_sector(user, sector):
        sector_name = sector.name if sector else "sem setor"
        raise PermissionDenied(
            f'Voce nao tem permissao para criar ou editar documentos no setor "{sector_name}". '
            f"Solicite ao Administrador que associe voce a este setor."
        )


def _ensure_can_publish(user):
    if user.role not in {UserRole.ANALYST, UserRole.ADMINISTRATOR}:
        raise PermissionDenied("Apenas analistas e administradores podem publicar documentos.")


def _ensure_can_request_publication(user):
    _ensure_internal_user(user)


def _ensure_can_request_unpublish(user):
    _ensure_internal_user(user)


def _generate_unique_slug(title: str, instance: Document | None = None) -> str:
    base_slug = slugify(title) or "documento"
    slug = base_slug
    counter = 1
    queryset = Document.objects.all()
    if instance and instance.pk:
        queryset = queryset.exclude(pk=instance.pk)
    while queryset.filter(slug=slug).exists():
        counter += 1
        slug = f"{base_slug}-{counter}"
    return slug


def _record_event(
    *,
    document: Document,
    action: str,
    from_status: str,
    to_status: str,
    requested_by,
    decided_by=None,
    note: str = "",
):
    return DocumentWorkflowEvent.objects.create(
        document=document,
        action=action,
        from_status=from_status,
        to_status=to_status,
        requested_by=requested_by,
        decided_by=decided_by,
        note=note,
    )


def _build_attachment_storage_name(filename: str) -> str:
    stem, extension = os.path.splitext(filename or "")
    safe_stem = slugify(stem) or "anexo"
    safe_extension = extension.lower()[:20]
    return f"document-attachments/{uuid4().hex}-{safe_stem}{safe_extension}"


def _next_version_numbers(document: Document, is_major_change: bool) -> tuple[int, int]:
    last_version = document.last_published_version
    if not last_version:
        return (1, 0)
    if is_major_change:
        return (last_version.version_major + 1, 0)
    return (last_version.version_major, last_version.version_minor + 1)


def store_editor_attachment(*, uploaded_file, uploaded_by) -> dict[str, str | int]:
    _ensure_internal_user(uploaded_by)
    if uploaded_file is None:
        raise ValidationError("Selecione um arquivo para anexar.")
    if uploaded_file.size > 10 * 1024 * 1024:
        raise ValidationError("O anexo excede o limite de 10 MB para esta etapa do editor.")

    storage_name = _build_attachment_storage_name(uploaded_file.name)
    saved_path = default_storage.save(storage_name, uploaded_file)
    return {
        "name": uploaded_file.name,
        "url": default_storage.url(saved_path),
        "size": uploaded_file.size,
    }


@transaction.atomic
def create_document(
    *,
    title,
    sector=None,
    folder,
    content,
    created_by,
    access_groups=None,
    require_acceptance: bool = False,
    linked_form=None,
    document_code: str = "",
    description: str = "",
    owner=None,
    tags: str = "",
    expires_at=None,
    review_at=None,
) -> Document:
    _ensure_internal_user(created_by)
    _ensure_sector_permission(created_by, sector)
    sanitized_content = sanitize_html_content(content or "")
    document = Document.objects.create(
        title=title,
        slug=_generate_unique_slug(title),
        sector=sector,
        folder=folder,
        require_acceptance=require_acceptance,
        linked_form=linked_form,
        document_code=document_code,
        description=description,
        owner=owner,
        tags=tags,
        expires_at=expires_at,
        review_at=review_at,
        current_content=sanitized_content,
        created_by=created_by,
        updated_by=created_by,
    )
    if access_groups is not None:
        document.access_groups.set(access_groups)
    _record_event(
        document=document,
        action=WorkflowAction.CREATE,
        from_status="",
        to_status=document.status,
        requested_by=created_by,
    )
    return document


@transaction.atomic
def update_document_draft(
    *,
    document: Document,
    updated_by,
    title: str,
    sector=None,
    folder,
    content: str,
    access_groups=None,
    require_acceptance: bool = False,
    linked_form=None,
    document_code: str = "",
    description: str = "",
    owner=None,
    tags: str = "",
    expires_at=None,
    review_at=None,
    note: str = "",
) -> Document:
    _ensure_internal_user(updated_by)
    _ensure_sector_permission(updated_by, sector)
    if document.status == DocumentStatus.PUBLISHED:
        raise ValidationError("Documentos publicados devem solicitar retirada antes de nova edicao.")
    sanitized_content = sanitize_html_content(content or "")
    previous_status = document.status
    document.title = title
    document.slug = _generate_unique_slug(title, instance=document)
    document.sector = sector
    document.folder = folder
    document.require_acceptance = require_acceptance
    document.linked_form = linked_form
    document.document_code = document_code
    document.description = description
    document.owner = owner
    document.tags = tags
    document.expires_at = expires_at
    document.review_at = review_at
    document.current_content = sanitized_content
    document.updated_by = updated_by
    document.save()
    if access_groups is not None:
        document.access_groups.set(access_groups)
    _record_event(
        document=document,
        action=WorkflowAction.EDIT_DRAFT,
        from_status=previous_status,
        to_status=document.status,
        requested_by=updated_by,
        note=note,
    )
    return document


@transaction.atomic
def request_publication(*, document: Document, requested_by, note: str = "") -> Document:
    _ensure_can_request_publication(requested_by)
    if document.status != DocumentStatus.DRAFT:
        raise ValidationError("A solicitacao de publicacao so e permitida para documentos em rascunho.")
    previous_status = document.status
    document.status = DocumentStatus.WAITING_APPROVAL
    document.pending_action = DocumentPendingAction.PUBLICATION
    document.publication_requested_at = timezone.now()
    document.updated_by = requested_by
    document.save(update_fields=["status", "pending_action", "publication_requested_at", "updated_by", "updated_at"])
    _record_event(
        document=document,
        action=WorkflowAction.REQUEST_PUBLICATION,
        from_status=previous_status,
        to_status=document.status,
        requested_by=requested_by,
        note=note,
    )
    return document


@transaction.atomic
def approve_publication(
    *,
    document: Document,
    decided_by,
    change_summary: str = "",
    note: str = "",
    is_major_change: bool = False,
) -> Document:
    _ensure_can_publish(decided_by)
    if document.status != DocumentStatus.WAITING_APPROVAL or document.pending_action != DocumentPendingAction.PUBLICATION:
        raise ValidationError("O documento nao esta aguardando aprovacao para publicacao.")
    now = timezone.now()
    major, minor = _next_version_numbers(document, is_major_change=is_major_change)
    version = DocumentVersion.objects.create(
        document=document,
        version_major=major,
        version_minor=minor,
        content_snapshot=document.current_content,
        change_summary=change_summary,
        is_major_change=is_major_change,
        published_by=decided_by,
        published_at=now,
    )
    previous_status = document.status
    document.status = DocumentStatus.PUBLISHED
    document.pending_action = DocumentPendingAction.NONE
    document.last_published_version = version
    document.publication_requested_at = None
    document.published_at = now
    document.updated_by = decided_by
    document.save(
        update_fields=[
            "status",
            "pending_action",
            "last_published_version",
            "publication_requested_at",
            "published_at",
            "updated_by",
            "updated_at",
        ]
    )
    _record_event(
        document=document,
        action=WorkflowAction.APPROVE_PUBLICATION,
        from_status=previous_status,
        to_status=document.status,
        requested_by=decided_by,
        decided_by=decided_by,
        note=note or change_summary,
    )
    return document


@transaction.atomic
def request_unpublish(*, document: Document, requested_by, note: str = "") -> Document:
    _ensure_can_request_unpublish(requested_by)
    if document.status != DocumentStatus.PUBLISHED:
        raise ValidationError("A retirada de publicacao so e permitida para documentos publicados.")
    previous_status = document.status
    document.status = DocumentStatus.WAITING_APPROVAL
    document.pending_action = DocumentPendingAction.UNPUBLISH
    document.publication_requested_at = timezone.now()
    document.updated_by = requested_by
    document.save(update_fields=["status", "pending_action", "publication_requested_at", "updated_by", "updated_at"])
    _record_event(
        document=document,
        action=WorkflowAction.REQUEST_UNPUBLISH,
        from_status=previous_status,
        to_status=document.status,
        requested_by=requested_by,
        note=note,
    )
    return document


@transaction.atomic
def approve_unpublish(*, document: Document, decided_by, note: str = "") -> Document:
    _ensure_can_publish(decided_by)
    if document.status != DocumentStatus.WAITING_APPROVAL or document.pending_action != DocumentPendingAction.UNPUBLISH:
        raise ValidationError("O documento nao esta aguardando aprovacao para retirada de publicacao.")
    previous_status = document.status
    document.status = DocumentStatus.DRAFT
    document.pending_action = DocumentPendingAction.NONE
    document.publication_requested_at = None
    document.published_at = None
    document.updated_by = decided_by
    document.save(update_fields=["status", "pending_action", "publication_requested_at", "published_at", "updated_by", "updated_at"])
    _record_event(
        document=document,
        action=WorkflowAction.APPROVE_UNPUBLISH,
        from_status=previous_status,
        to_status=document.status,
        requested_by=decided_by,
        decided_by=decided_by,
        note=note,
    )
    return document


@transaction.atomic
def accept_document(*, document: Document, user) -> tuple:
    """
    Registra o aceite do usuário para a versão publicada atual.
    Retorna (DocumentAcceptance, created: bool).

    O aceite é vinculado à versão atual — ao republicar (nova versão),
    o aceite anterior não vale mais para a nova versão.
    """
    if document.status != DocumentStatus.PUBLISHED:
        raise ValidationError("Apenas documentos publicados podem ser aceitos.")
    if not document.require_acceptance:
        raise ValidationError("Este documento nao requer aceite.")
    if not document.last_published_version_id:
        raise ValidationError("Este documento nao possui versao publicada.")

    acceptance, created = DocumentAcceptance.objects.get_or_create(
        document=document,
        document_version=document.last_published_version,
        user=user,
    )
    return acceptance, created
