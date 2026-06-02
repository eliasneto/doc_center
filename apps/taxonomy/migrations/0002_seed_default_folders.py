from django.db import migrations

from apps.taxonomy.constants import DOCUMENT_FOLDER_SEED_DATA


def seed_folders(apps, schema_editor):
    DocumentFolder = apps.get_model("taxonomy", "DocumentFolder")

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


class Migration(migrations.Migration):
    dependencies = [
        ("taxonomy", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_folders, migrations.RunPython.noop),
    ]
