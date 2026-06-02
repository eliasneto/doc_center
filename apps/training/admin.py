from django.contrib import admin

from apps.core.admin import AdministratorOnlyAdminMixin
from apps.training.models import Training, TrainingEnrollment, TrainingModule


class TrainingModuleInline(admin.TabularInline):
    model = TrainingModule
    extra = 0
    fields = ("title", "content_type", "sort_order")
    ordering = ("sort_order",)


@admin.register(Training)
class TrainingAdmin(AdministratorOnlyAdminMixin):
    inlines = (TrainingModuleInline,)
    list_display = ("title", "status", "module_count", "enrollment_count", "created_by", "created_at")
    list_filter = ("status",)
    search_fields = ("title", "description")
    readonly_fields = ("slug", "created_by", "updated_by", "created_at", "updated_at")
    filter_horizontal = ("access_groups",)


@admin.register(TrainingEnrollment)
class TrainingEnrollmentAdmin(AdministratorOnlyAdminMixin):
    list_display = ("user", "training", "progress_percent", "is_complete", "enrolled_at")
    list_filter = ("training", "completed_at")
    search_fields = ("user__username", "training__title")
    readonly_fields = ("enrolled_at", "enrolled_at", "completed_at")

    def has_add_permission(self, request):
        return False
