from django.contrib import admin

from apps.core.admin import AdministratorOnlyAdminMixin
from apps.forms.models import Form, FormField, FormResponse


class FormFieldInline(admin.TabularInline):
    model = FormField
    extra = 0
    fields = ("label", "field_type", "is_required", "sort_order", "options")
    ordering = ("sort_order",)


@admin.register(Form)
class FormAdmin(AdministratorOnlyAdminMixin):
    inlines = (FormFieldInline,)
    list_display = ("title", "status", "allow_multiple_responses", "created_by", "created_at")
    list_filter = ("status", "allow_multiple_responses")
    search_fields = ("title", "description")
    readonly_fields = ("slug", "created_by", "updated_by", "created_at", "updated_at")
    filter_horizontal = ("access_groups",)


@admin.register(FormResponse)
class FormResponseAdmin(AdministratorOnlyAdminMixin):
    list_display = ("form", "responded_by", "is_complete", "responded_at")
    list_filter = ("is_complete", "form")
    search_fields = ("form__title", "responded_by__username")
    readonly_fields = ("form", "responded_by", "responded_at", "is_complete")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return self.has_view_permission(request, obj=obj)
