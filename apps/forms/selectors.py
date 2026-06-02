from apps.accounts.models import Sector
from apps.accounts.selectors import filter_by_access_groups
from apps.core.tree_builders import build_sector_tree
from apps.forms.models import Form, FormResponse, FormStatus
from apps.taxonomy.models import DocumentFolder


def list_gestao_forms(*, created_by=None):
    queryset = (
        Form.objects.select_related("folder", "created_by", "updated_by")
        .prefetch_related("access_groups")
        .order_by("-created_at")
    )
    if created_by is not None:
        queryset = queryset.filter(created_by=created_by)
    return queryset


def list_published_forms_for_user(user):
    queryset = Form.objects.filter(status=FormStatus.PUBLISHED).select_related("folder", "sector")
    return filter_by_access_groups(queryset, user).order_by("-created_at")


def _build_form_leaf_node(form):
    return {
        "key": f"form-{form.pk}",
        "kind": "formulario",
        "title": form.title,
        "caption": "Formulario publicado",
        "status": "Publicado",
        "meta": form.description[:60] if form.description else "",
        "count": "",
        "slug": form.slug,
        "detail_url": f"/app/formularios/{form.slug}/",
        "children": [],
    }


def build_published_forms_tree_nodes(user=None):
    all_sectors = list(Sector.objects.filter(is_active=True).order_by("sort_order", "name"))
    all_folders = list(DocumentFolder.objects.filter(is_active=True).order_by("sort_order", "name"))

    base_qs = (
        Form.objects.filter(status=FormStatus.PUBLISHED)
        .select_related("sector", "folder")
        .order_by("title")
    )
    if user is not None:
        base_qs = filter_by_access_groups(base_qs, user)

    return build_sector_tree(
        all_sectors=all_sectors,
        all_items=list(base_qs),
        all_folders=all_folders,
        node_builder=_build_form_leaf_node,
        sector_key_prefix="form-sector",
    )


def get_form_with_fields(slug: str):
    from django.shortcuts import get_object_or_404
    return get_object_or_404(
        Form.objects.prefetch_related("fields", "access_groups"),
        slug=slug,
        status=FormStatus.PUBLISHED,
    )


def user_has_responded(form: Form, user) -> bool:
    return FormResponse.objects.filter(
        form=form, responded_by=user, is_complete=True
    ).exists()


def list_form_responses(form: Form):
    return (
        FormResponse.objects.filter(form=form, is_complete=True)
        .select_related("responded_by")
        .prefetch_related("answers__field")
        .order_by("-responded_at")
    )


def serialize_gestao_forms(queryset):
    return [
        {
            "id": f.pk,
            "title": f.title,
            "slug": f.slug,
            "status": f.status,
            "status_label": f.get_status_display(),
            "folder_path": f.folder.get_full_path() if f.folder_id else "",
            "response_count": f.response_count,
            "field_count": f.fields.count(),
            "allow_multiple_responses": f.allow_multiple_responses,
            "created_by_name": f.created_by.display_name,
            "created_at": f.created_at,
            "updated_at": f.updated_at,
        }
        for f in queryset
    ]
