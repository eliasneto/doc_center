from django.contrib import admin

from apps.core.admin import AdministratorOnlyAdminMixin
from apps.taxonomy.models import DocumentFolder


@admin.register(DocumentFolder)
class DocumentFolderAdmin(AdministratorOnlyAdminMixin):
    list_display = ("full_path_display", "parent", "sort_order", "is_active", "is_system")
    list_filter = ("is_active", "parent")
    search_fields = ("name",)
    ordering = ("sort_order", "name")
    readonly_fields = ("created_at", "updated_at")
    raw_id_fields = ("parent",)

    @admin.display(description="Caminho completo")
    def full_path_display(self, obj):
        return obj.get_full_path()

    def save_model(self, request, obj, form, change):
        if not change:
            obj.is_system = False
        super().save_model(request, obj, form, change)
