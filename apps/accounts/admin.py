from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from apps.accounts.models import ContentGroup, Sector, User
from apps.accounts.services import sync_staff_flags
from apps.core.admin import AdministratorOnlyAdminMixin


@admin.register(Sector)
class SectorAdmin(AdministratorOnlyAdminMixin):
    list_display = ("name", "sort_order", "is_active", "member_count")
    list_filter = ("is_active",)
    search_fields = ("name", "description")
    readonly_fields = ("created_at", "updated_at")
    ordering = ("sort_order", "name")

    @admin.display(description="Membros")
    def member_count(self, obj):
        return obj.members.filter(is_active=True).count()


@admin.register(ContentGroup)
class ContentGroupAdmin(AdministratorOnlyAdminMixin):
    list_display = ("name", "is_active", "member_count", "created_at")
    list_filter = ("is_active",)
    search_fields = ("name", "description")
    readonly_fields = ("created_at", "updated_at")
    ordering = ("name",)

    @admin.display(description="Membros")
    def member_count(self, obj):
        return obj.members.filter(is_active=True).count()


@admin.register(User)
class UserAdmin(AdministratorOnlyAdminMixin, DjangoUserAdmin):
    fieldsets = (
        (None, {"fields": ("username", "password")}),
        ("Informacoes pessoais", {"fields": ("full_name", "first_name", "last_name", "email", "role")}),
        (
            "Setores",
            {
                "fields": ("sectors",),
                "description": "Setores nos quais este usuario pode criar e editar documentos.",
            },
        ),
        (
            "Grupos de acesso",
            {
                "fields": ("content_groups",),
                "description": "Defina a quais grupos este usuario pertence. O conteudo associado a esses grupos ficara disponivel para ele.",
            },
        ),
        (
            "Permissoes do sistema",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
                "classes": ("collapse",),
            },
        ),
        ("Datas importantes", {"fields": ("last_login", "date_joined", "created_at", "updated_at")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("username", "full_name", "email", "role", "password1", "password2"),
            },
        ),
    )
    list_display = ("username", "email", "role", "is_active", "group_list")
    list_filter = ("role", "is_active", "content_groups")
    search_fields = ("username", "full_name", "email")
    ordering = ("username",)
    readonly_fields = ("created_at", "updated_at", "last_login", "date_joined")
    filter_horizontal = ("sectors", "content_groups",)

    @admin.display(description="Grupos")
    def group_list(self, obj):
        groups = obj.content_groups.filter(is_active=True)
        if not groups.exists():
            return "Sem grupo"
        return ", ".join(g.name for g in groups[:3]) + ("..." if groups.count() > 3 else "")

    def save_model(self, request, obj, form, change):
        sync_staff_flags(obj)
        super().save_model(request, obj, form, change)
