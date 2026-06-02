from django.shortcuts import get_object_or_404

from apps.accounts.models import Sector
from apps.accounts.selectors import filter_by_access_groups
from apps.core.tree_builders import build_sector_tree
from apps.taxonomy.models import DocumentFolder
from apps.training.models import Training, TrainingEnrollment, TrainingModule, TrainingStatus


def list_gestao_trainings():
    return (
        Training.objects.select_related("folder", "created_by", "updated_by")
        .prefetch_related("access_groups", "modules", "enrollments")
        .order_by("-created_at")
    )


def list_published_trainings_for_user(user):
    queryset = Training.objects.filter(status=TrainingStatus.PUBLISHED).select_related("folder", "sector")
    return filter_by_access_groups(queryset, user).order_by("-created_at")


def _build_training_leaf_node(training):
    meta = ""
    if training.estimated_duration_minutes:
        meta = f"{training.estimated_duration_minutes} min"
    return {
        "key": f"training-{training.pk}",
        "kind": "treinamento",
        "title": training.title,
        "caption": "Treinamento publicado",
        "status": "Publicado",
        "meta": meta,
        "count": "",
        "slug": training.slug,
        "detail_url": f"/app/treinamentos/{training.slug}/",
        "children": [],
    }


def build_published_trainings_tree_nodes(user=None):
    all_sectors = list(Sector.objects.filter(is_active=True).order_by("sort_order", "name"))
    all_folders = list(DocumentFolder.objects.filter(is_active=True).order_by("sort_order", "name"))

    base_qs = (
        Training.objects.filter(status=TrainingStatus.PUBLISHED)
        .select_related("sector", "folder")
        .order_by("title")
    )
    if user is not None:
        base_qs = filter_by_access_groups(base_qs, user)

    return build_sector_tree(
        all_sectors=all_sectors,
        all_items=list(base_qs),
        all_folders=all_folders,
        node_builder=_build_training_leaf_node,
        sector_key_prefix="training-sector",
    )


def get_training_with_modules(slug: str):
    return get_object_or_404(
        Training.objects.prefetch_related("modules", "access_groups"),
        slug=slug,
        status=TrainingStatus.PUBLISHED,
    )


def get_enrollment(training: Training, user):
    try:
        return TrainingEnrollment.objects.prefetch_related("completions").get(
            training=training, user=user
        )
    except TrainingEnrollment.DoesNotExist:
        return None


def get_completed_module_ids(enrollment: TrainingEnrollment) -> set:
    if not enrollment:
        return set()
    return set(enrollment.completions.values_list("module_id", flat=True))


def serialize_gestao_trainings(queryset):
    return [
        {
            "id": t.pk,
            "title": t.title,
            "slug": t.slug,
            "status": t.status,
            "status_label": t.get_status_display(),
            "folder_path": t.folder.get_full_path() if t.folder_id else "",
            "module_count": t.module_count,
            "enrollment_count": t.enrollment_count,
            "completion_count": t.completion_count,
            "estimated_duration_minutes": t.estimated_duration_minutes,
            "created_by_name": t.created_by.display_name,
            "created_at": t.created_at,
        }
        for t in queryset
    ]


def get_training_progress_report(training: Training):
    enrollments = (
        TrainingEnrollment.objects.filter(training=training)
        .select_related("user")
        .prefetch_related("completions__module")
        .order_by("-enrolled_at")
    )
    modules = list(training.modules.order_by("sort_order"))
    return {
        "training": training,
        "modules": modules,
        "total_enrolled": enrollments.count(),
        "total_completed": enrollments.filter(completed_at__isnull=False).count(),
        "avg_progress": int(
            sum(e.progress_percent for e in enrollments) / max(enrollments.count(), 1)
        ),
        "rows": [
            {
                "user_name": e.user.display_name,
                "progress_percent": e.progress_percent,
                "is_complete": e.is_complete,
                "enrolled_at": e.enrolled_at,
                "completed_at": e.completed_at,
                "completed_module_ids": set(e.completions.values_list("module_id", flat=True)),
            }
            for e in enrollments
        ],
    }
