from django.contrib import admin


class AdministratorOnlyAdminMixin(admin.ModelAdmin):
    """
    Restrict model visibility in Django Admin to application administrators.
    """

    admin_role_value = "administrador"

    def _has_administrator_role(self, request):
        user = request.user
        return bool(
            user.is_active
            and (
                user.is_superuser
                or (user.is_staff and getattr(user, "role", None) == self.admin_role_value)
            )
        )

    def has_module_permission(self, request):
        return self._has_administrator_role(request)

    def has_view_permission(self, request, obj=None):
        return self._has_administrator_role(request)

    def has_add_permission(self, request):
        return self._has_administrator_role(request)

    def has_change_permission(self, request, obj=None):
        return self._has_administrator_role(request)

    def has_delete_permission(self, request, obj=None):
        return self._has_administrator_role(request)
