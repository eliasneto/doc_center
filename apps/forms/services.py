from __future__ import annotations

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from apps.accounts.models import UserRole
from apps.forms.models import Form, FormField, FormFieldType, FormResponse, FormResponseAnswer, FormStatus


def _ensure_gestao_user(user):
    if user.role == UserRole.USER_FINAL:
        raise PermissionDenied("Usuarios finais nao podem gerenciar formularios.")


def _generate_unique_slug(title: str, instance: Form | None = None) -> str:
    base_slug = slugify(title) or "formulario"
    slug = base_slug
    counter = 1
    queryset = Form.objects.all()
    if instance and instance.pk:
        queryset = queryset.exclude(pk=instance.pk)
    while queryset.filter(slug=slug).exists():
        counter += 1
        slug = f"{base_slug}-{counter}"
    return slug


@transaction.atomic
def create_form(
    *,
    title: str,
    description: str = "",
    sector=None,
    folder=None,
    allow_multiple_responses: bool = False,
    access_groups=None,
    created_by,
) -> Form:
    _ensure_gestao_user(created_by)
    form = Form.objects.create(
        title=title,
        slug=_generate_unique_slug(title),
        description=description,
        sector=sector,
        folder=folder,
        allow_multiple_responses=allow_multiple_responses,
        created_by=created_by,
        updated_by=created_by,
    )
    if access_groups is not None:
        form.access_groups.set(access_groups)
    return form


@transaction.atomic
def update_form_draft(
    *,
    form: Form,
    title: str,
    description: str,
    sector=None,
    folder=None,
    allow_multiple_responses: bool = False,
    access_groups=None,
    updated_by,
) -> Form:
    _ensure_gestao_user(updated_by)
    if form.status == FormStatus.PUBLISHED:
        raise ValidationError("Formularios publicados nao podem ser editados. Despublique antes.")
    form.title = title
    form.slug = _generate_unique_slug(title, instance=form)
    form.description = description
    form.sector = sector
    form.folder = folder
    form.allow_multiple_responses = allow_multiple_responses
    form.updated_by = updated_by
    form.save()
    if access_groups is not None:
        form.access_groups.set(access_groups)
    return form


@transaction.atomic
def replace_form_fields(*, form: Form, fields_data: list[dict]) -> list[FormField]:
    """
    Substitui todos os campos do formulario. Recebe lista de dicts:
    [{"label": ..., "field_type": ..., "is_required": ..., "options": [...]}]
    """
    if form.status == FormStatus.PUBLISHED:
        raise ValidationError("Nao e possivel alterar campos de um formulario publicado.")
    form.fields.all().delete()
    created = []
    for index, data in enumerate(fields_data):
        field = FormField.objects.create(
            form=form,
            label=data["label"],
            field_type=data["field_type"],
            is_required=data.get("is_required", True),
            sort_order=index,
            options=data.get("options") or [],
        )
        created.append(field)
    return created


@transaction.atomic
def publish_form(*, form: Form, published_by) -> Form:
    _ensure_gestao_user(published_by)
    if form.status == FormStatus.PUBLISHED:
        raise ValidationError("Formulario ja esta publicado.")
    if not form.fields.exists():
        raise ValidationError("Adicione pelo menos um campo antes de publicar.")
    form.status = FormStatus.PUBLISHED
    form.updated_by = published_by
    form.save(update_fields=["status", "updated_by", "updated_at"])
    return form


@transaction.atomic
def unpublish_form(*, form: Form, unpublished_by) -> Form:
    _ensure_gestao_user(unpublished_by)
    if form.status != FormStatus.PUBLISHED:
        raise ValidationError("Formulario nao esta publicado.")
    form.status = FormStatus.DRAFT
    form.updated_by = unpublished_by
    form.save(update_fields=["status", "updated_by", "updated_at"])
    return form


@transaction.atomic
def submit_form_response(*, form: Form, user, answers: dict) -> FormResponse:
    """
    Registra a resposta de um usuario.
    answers = {field_pk: value_str}  (para multipla_escolha: valor separado por \\n)
    """
    if form.status != FormStatus.PUBLISHED:
        raise ValidationError("Formulario nao esta disponivel para resposta.")

    if not form.allow_multiple_responses:
        if FormResponse.objects.filter(form=form, responded_by=user, is_complete=True).exists():
            raise ValidationError("Voce ja respondeu este formulario.")

    response = FormResponse.objects.create(
        form=form,
        responded_by=user,
        is_complete=False,
    )

    fields = {f.pk: f for f in form.fields.all()}
    for field_pk, field in fields.items():
        value = answers.get(str(field_pk), "")
        if field.is_required and not value:
            response.delete()
            raise ValidationError(f'O campo "{field.label}" e obrigatorio.')
        FormResponseAnswer.objects.create(
            response=response,
            field=field,
            value=value,
        )

    response.is_complete = True
    response.responded_at = timezone.now()
    response.save(update_fields=["is_complete", "responded_at"])

    # Auto-aceite: se este formulário está vinculado a documentos publicados
    # com require_acceptance, cria DocumentAcceptance para cada um.
    _auto_accept_linked_documents(form=form, user=user)

    return response


def _auto_accept_linked_documents(*, form, user):
    """
    Cria DocumentAcceptance para todos os documentos publicados
    que têm este formulário vinculado e exigem aceite.
    Chamado automaticamente após a resposta ser salva.
    """
    try:
        from apps.documents.models import Document, DocumentAcceptance, DocumentStatus
    except ImportError:
        return

    linked_docs = (
        Document.objects
        .filter(
            linked_form=form,
            status=DocumentStatus.PUBLISHED,
        )
        .select_related("last_published_version")
    )

    for doc in linked_docs:
        if not doc.last_published_version_id:
            continue
        DocumentAcceptance.objects.get_or_create(
            document=doc,
            document_version=doc.last_published_version,
            user=user,
        )
