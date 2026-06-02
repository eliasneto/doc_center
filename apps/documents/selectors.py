from django.db.models import Q

from apps.accounts.models import Sector
from apps.accounts.selectors import filter_by_access_groups, get_user_allowed_sectors
from apps.core.tree_builders import build_sector_tree
from apps.documents.models import Document, DocumentAcceptance, DocumentStatus
from apps.taxonomy.models import DocumentFolder


def user_has_accepted_current_version(document: Document, user) -> bool:
    """
    Verifica se o usuário já aceitou a versão publicada atual do documento.
    Retorna True se não exige aceite (require_acceptance=False).
    Retorna False se o documento não tem versão publicada.
    O aceite é resetado automaticamente quando uma nova versão é publicada.
    """
    if not document.require_acceptance:
        return True
    if not document.last_published_version_id:
        return False
    return DocumentAcceptance.objects.filter(
        document=document,
        document_version_id=document.last_published_version_id,
        user=user,
    ).exists()


def get_acceptance_record(document: Document, user):
    """Retorna o registro de aceite do usuário para a versão atual, ou None."""
    if not document.last_published_version_id:
        return None
    return DocumentAcceptance.objects.filter(
        document=document,
        document_version_id=document.last_published_version_id,
        user=user,
    ).first()


def list_document_acceptances(document: Document):
    """Lista todos os aceites de um documento (versão atual)."""
    if not document.last_published_version_id:
        return DocumentAcceptance.objects.none()
    return (
        DocumentAcceptance.objects
        .filter(document=document, document_version_id=document.last_published_version_id)
        .select_related("user")
        .order_by("-accepted_at")
    )


def list_admin_documents():
    return (
        Document.objects.select_related(
            "sector",
            "folder",
            "created_by",
            "updated_by",
            "last_published_version",
        )
        .prefetch_related("workflow_events")
        .order_by("title")
    )


def list_system_manager_documents(*, status=None, folder_id=None, sector_id=None, user=None):
    from apps.accounts.models import UserRole

    queryset = Document.objects.select_related(
        "sector",
        "folder",
        "folder__parent",
        "created_by",
        "updated_by",
        "last_published_version",
    ).order_by("sector__sort_order", "sector__name", "folder__sort_order", "folder__name", "title")

    # Analistas e Operadores só veem documentos dos seus grupos ou que criaram
    if user is not None and user.role not in {UserRole.ADMINISTRATOR}:
        user_group_ids = list(
            user.content_groups.filter(is_active=True).values_list("pk", flat=True)
        )
        queryset = queryset.filter(
            Q(access_groups__pk__in=user_group_ids) | Q(created_by=user)
        ).distinct()

    if status in DocumentStatus.values:
        queryset = queryset.filter(status=status)
    if folder_id:
        queryset = queryset.filter(folder_id=folder_id)
    if sector_id:
        queryset = queryset.filter(sector_id=sector_id)
    return queryset


def list_system_manager_document_filter_options(user=None):
    if user is not None:
        sector_qs = get_user_allowed_sectors(user)
    else:
        sector_qs = Sector.objects.filter(is_active=True).order_by("sort_order", "name")

    return {
        "status_options": [
            {"value": "", "label": "Todos os status"},
            *[{"value": v, "label": l} for v, l in DocumentStatus.choices],
        ],
        "sector_options": [
            {"value": "", "label": "Todos os setores"},
            *[{"value": s.pk, "label": s.name} for s in sector_qs],
        ],
        "folder_options": [
            {"value": "", "label": "Todas as pastas"},
            *[
                {"value": f.pk, "label": str(f)}
                for f in DocumentFolder.objects.filter(is_active=True).order_by("sort_order", "name")
            ],
        ],
    }


def _document_validity_status(document):
    """Retorna 'expired', 'expiring_soon', 'valid' ou None."""
    if not document.expires_at:
        return None
    from datetime import date, timedelta
    today = date.today()
    if document.expires_at < today:
        return "expired"
    if document.expires_at <= today + timedelta(days=30):
        return "expiring_soon"
    return "valid"


def serialize_system_manager_documents(*, status=None, folder_id=None, sector_id=None, user=None):
    from datetime import date
    today = date.today()
    return [
        {
            "id": document.pk,
            "title": document.title,
            "document_code": document.document_code,
            "description": document.description,
            "status": document.status,
            "status_label": document.get_status_display(),
            "sector_id": document.sector_id,
            "sector_name": document.sector.name if document.sector_id else "",
            "folder_id": document.folder_id,
            "folder_path": document.folder.get_full_path() if document.folder_id else "",
            "expires_at": document.expires_at,
            "review_at": document.review_at,
            "validity_status": _document_validity_status(document),
            "require_acceptance": document.require_acceptance,
            "tags": document.tags,
            "current_version_label": document.current_version_label,
            "created_by_name": document.created_by.display_name,
            "updated_by_name": document.updated_by.display_name,
            "created_at": document.created_at,
            "updated_at": document.updated_at,
            "published_at": document.published_at,
            "pending_action": document.pending_action,
        }
        for document in list_system_manager_documents(
            status=status, folder_id=folder_id, sector_id=sector_id, user=user
        )
    ]


def serialize_system_manager_linkable_documents():
    return [
        {
            "id": document.pk,
            "title": document.title,
            "status": document.get_status_display(),
            "folder_path": document.folder.get_full_path() if document.folder_id else "",
        }
        for document in list_system_manager_documents(status=DocumentStatus.PUBLISHED)
    ]


def _build_document_node(document):
    version_label = document.current_version_label if document.last_published_version_id else "-"
    from datetime import date
    is_expired = document.expires_at and document.expires_at < date.today()
    code_prefix = f"[{document.document_code}] " if document.document_code else ""
    return {
        "key": f"document-{document.pk}",
        "kind": "documento",
        "title": f"{code_prefix}{document.title}",
        "caption": document.description or "Documento publicado",
        "status": "Vencido" if is_expired else "Publicado",
        "meta": f"Versao {version_label}",
        "count": "",
        "slug": document.slug,
        "require_acceptance": document.require_acceptance,
        "is_expired": is_expired,
        "detail_url": f"/app/documentos/{document.slug}/",
        "children": [],
    }


def _build_system_manager_document_node(document):
    return {
        "key": f"system-document-{document.pk}",
        "kind": "documento",
        "title": document.title,
        "caption": document.folder.get_full_path() if document.folder_id else "Sem pasta",
        "status": document.get_status_display(),
        "meta": f"Versao {document.current_version_label}",
        "count": "",
        "children": [],
    }




# ──────────────────────────────────────────────────────────────────────────────
# Árvore pública (módulo Documentos) — Setor → Pasta → Documento
# ──────────────────────────────────────────────────────────────────────────────

def build_published_documents_tree_nodes(user=None):
    all_sectors = list(Sector.objects.filter(is_active=True).order_by("sort_order", "name"))
    all_folders = list(DocumentFolder.objects.filter(is_active=True).order_by("sort_order", "name"))

    base_qs = (
        Document.objects.filter(status=DocumentStatus.PUBLISHED)
        .select_related("last_published_version", "sector")
        .order_by("title")
    )
    if user is not None:
        base_qs = filter_by_access_groups(base_qs, user)
    all_docs = list(base_qs)

    return build_sector_tree(
        all_sectors=all_sectors,
        all_items=all_docs,
        all_folders=all_folders,
        node_builder=_build_document_node,
        sector_key_prefix="sector",
    )


# ──────────────────────────────────────────────────────────────────────────────
# Árvore do Gerenciador (Gestão) — Setor → Pasta → Documento (todos os status)
# ──────────────────────────────────────────────────────────────────────────────

def build_system_manager_document_tree_nodes(*, status=None, folder_id=None, sector_id=None, user=None):
    from apps.accounts.models import UserRole

    all_folders = list(DocumentFolder.objects.filter(is_active=True).order_by("sort_order", "name"))
    all_docs = list(
        list_system_manager_documents(status=status, folder_id=folder_id, sector_id=sector_id, user=user)
    )

    # Restringe setores visíveis para não-admins
    if user and user.role != UserRole.ADMINISTRATOR:
        allowed_sector_ids = set(
            get_user_allowed_sectors(user).values_list("pk", flat=True)
        )
        all_docs = [d for d in all_docs if d.sector_id in allowed_sector_ids or d.sector_id is None]
        visible_sectors = list(
            Sector.objects.filter(pk__in=allowed_sector_ids, is_active=True).order_by("sort_order", "name")
        )
    else:
        visible_sectors = list(Sector.objects.filter(is_active=True).order_by("sort_order", "name"))

    return build_sector_tree(
        all_sectors=visible_sectors,
        all_items=all_docs,
        all_folders=all_folders,
        node_builder=_build_system_manager_document_node,
        sector_key_prefix="system-sector",
    )
