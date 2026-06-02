from django.db import migrations

SECTOR_SEED_DATA = [
    {"name": "TI",              "sort_order": 1},
    {"name": "Administracao",   "sort_order": 2},
    {"name": "Financeiro",      "sort_order": 3},
    {"name": "Recursos Humanos","sort_order": 4},
    {"name": "Operacoes",       "sort_order": 5},
    {"name": "Juridico",        "sort_order": 6},
    {"name": "Comercial",       "sort_order": 7},
]


def seed_sectors(apps, schema_editor):
    Sector = apps.get_model("accounts", "Sector")
    for data in SECTOR_SEED_DATA:
        Sector.objects.get_or_create(
            name=data["name"],
            defaults={"sort_order": data["sort_order"], "is_active": True},
        )


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0003_sector_user_sectors"),
    ]

    operations = [
        migrations.RunPython(seed_sectors, migrations.RunPython.noop),
    ]
