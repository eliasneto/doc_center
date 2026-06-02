from apps.taxonomy.models import DocumentFolder
from apps.taxonomy.constants import DOCUMENT_FOLDER_SEED_DATA


def ensure_default_folders():
    created = {"folders": 0}

    for folder_data in DOCUMENT_FOLDER_SEED_DATA:
        root_folder, _ = DocumentFolder.objects.get_or_create(
            parent=None,
            name=folder_data["name"],
            defaults={
                "sort_order": folder_data["sort_order"],
                "is_active": True,
                "is_system": True,
            },
        )
        created["folders"] += 1

        for child_data in folder_data.get("children", []):
            DocumentFolder.objects.get_or_create(
                parent=root_folder,
                name=child_data["name"],
                defaults={
                    "sort_order": child_data["sort_order"],
                    "is_active": True,
                    "is_system": True,
                },
            )
            created["folders"] += 1

    return created
