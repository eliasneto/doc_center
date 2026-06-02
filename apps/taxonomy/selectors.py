from apps.taxonomy.models import DocumentFolder


def list_active_folders():
    return DocumentFolder.objects.filter(is_active=True).order_by("sort_order", "name")


def list_root_active_folders():
    return DocumentFolder.objects.filter(
        parent__isnull=True,
        is_active=True,
    ).order_by("sort_order", "name")
