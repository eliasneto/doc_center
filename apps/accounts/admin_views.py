from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views.generic import FormView, TemplateView

from apps.accounts.admin_forms import ContentGroupForm, DocumentFolderForm, SectorForm, UserCreateForm, UserEditForm
from apps.accounts.models import ContentGroup, Sector, User, UserRole
from apps.taxonomy.models import DocumentFolder
from apps.accounts.services import sync_staff_flags
from apps.accounts.views import build_navigation_sections


class AdminRequiredMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if request.user.role != UserRole.ADMINISTRATOR:
            raise PermissionDenied("Apenas administradores podem acessar este modulo.")
        return super().dispatch(request, *args, **kwargs)


def _admin_base_context(user, *, active_route="admin", page_title, topbar_title):
    return {
        "page_title": page_title,
        "topbar_eyebrow": "Administrador",
        "topbar_title": topbar_title,
        "system_status_label": "Sistema online",
        "app_brand_primary": "doc",
        "app_brand_secondary": "control",
        "app_brand_accent": "secure",
        "app_product_name_one": "Gestao de",
        "app_product_name_two": "Documentos",
        "app_product_tagline": "Painel interno",
        "app_footer_note": "DocControl - plataforma interna de documentos",
        "current_user_name": user.display_name,
        "current_user_role": user.get_role_display(),
        "user_avatar_letter": user.display_name[:1].upper(),
        "logout_url": reverse("logout"),
        "navigation_sections": build_navigation_sections(user),
        "active_route": active_route,
        "admin_home_url": reverse("admin-home"),
        "admin_groups_url": reverse("admin-groups"),
        "admin_users_url": reverse("admin-users"),
        "admin_sectors_url": reverse("admin-sectors"),
        "admin_folders_url": reverse("admin-folders"),
    }


# ─── GRUPOS ────────────────────────────────────────────────────────────────────

class AdminGroupsListView(AdminRequiredMixin, TemplateView):
    template_name = "app/pages/admin_groups_list.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        groups = ContentGroup.objects.prefetch_related("members").order_by("name")
        context.update(
            _admin_base_context(
                self.request.user,
                page_title="Grupos de acesso | Administrador",
                topbar_title="Grupos de acesso",
            )
        )
        context["groups"] = [
            {
                "id": g.pk,
                "name": g.name,
                "description": g.description,
                "is_active": g.is_active,
                "member_count": g.members.filter(is_active=True).count(),
                "edit_url": reverse("admin-group-edit", args=[g.pk]),
            }
            for g in groups
        ]
        context["admin_group_create_url"] = reverse("admin-group-create")
        return context


class AdminGroupCreateView(AdminRequiredMixin, TemplateView):
    template_name = "app/pages/admin_groups_form.html"

    def get_context_data(self, form=None, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            _admin_base_context(
                self.request.user,
                page_title="Criar grupo | Administrador",
                topbar_title="Novo grupo de acesso",
            )
        )
        context["form"] = form or ContentGroupForm()
        context["form_action"] = reverse("admin-group-create")
        context["form_title"] = "Criar grupo de acesso"
        context["form_submit_label"] = "Criar grupo"
        return context

    def get(self, request, *args, **kwargs):
        return self.render_to_response(self.get_context_data())

    def post(self, request, *args, **kwargs):
        form = ContentGroupForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, f'Grupo "{form.cleaned_data["name"]}" criado com sucesso.')
            return redirect(reverse("admin-groups"))
        return self.render_to_response(self.get_context_data(form=form))


class AdminGroupEditView(AdminRequiredMixin, TemplateView):
    template_name = "app/pages/admin_groups_form.html"

    def get_group(self):
        return get_object_or_404(ContentGroup, pk=self.kwargs["group_id"])

    def get_context_data(self, form=None, group=None, **kwargs):
        context = super().get_context_data(**kwargs)
        group = group or self.get_group()
        context.update(
            _admin_base_context(
                self.request.user,
                page_title=f"Editar {group.name} | Administrador",
                topbar_title="Editar grupo de acesso",
            )
        )
        context["form"] = form or ContentGroupForm(instance=group)
        context["form_action"] = reverse("admin-group-edit", args=[group.pk])
        context["form_title"] = f"Editar: {group.name}"
        context["form_submit_label"] = "Salvar alteracoes"
        context["group"] = group
        return context

    def get(self, request, *args, **kwargs):
        return self.render_to_response(self.get_context_data())

    def post(self, request, *args, **kwargs):
        group = self.get_group()
        form = ContentGroupForm(request.POST, instance=group)
        if form.is_valid():
            form.save()
            messages.success(request, f'Grupo "{group.name}" atualizado com sucesso.')
            return redirect(reverse("admin-groups"))
        return self.render_to_response(self.get_context_data(form=form, group=group))


# ─── USUÁRIOS ──────────────────────────────────────────────────────────────────

class AdminUsersListView(AdminRequiredMixin, TemplateView):
    template_name = "app/pages/admin_users_list.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        users = (
            User.objects.prefetch_related("content_groups")
            .order_by("full_name", "username")
        )
        context.update(
            _admin_base_context(
                self.request.user,
                page_title="Usuarios | Administrador",
                topbar_title="Usuarios do sistema",
            )
        )
        context["users"] = [
            {
                "id": u.pk,
                "display_name": u.display_name,
                "username": u.username,
                "email": u.email,
                "role_label": u.get_role_display(),
                "is_active": u.is_active,
                "groups": ", ".join(g.name for g in u.content_groups.filter(is_active=True)) or "Sem grupo",
                "edit_url": reverse("admin-user-edit", args=[u.pk]),
            }
            for u in users
        ]
        context["admin_user_create_url"] = reverse("admin-user-create")
        return context


class AdminUserCreateView(AdminRequiredMixin, TemplateView):
    template_name = "app/pages/admin_users_form.html"

    def get_context_data(self, form=None, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            _admin_base_context(
                self.request.user,
                page_title="Criar usuario | Administrador",
                topbar_title="Novo usuario",
            )
        )
        context["form"] = form or UserCreateForm()
        context["form_action"] = reverse("admin-user-create")
        context["form_title"] = "Criar usuario"
        context["form_submit_label"] = "Criar usuario"
        context["is_create"] = True
        return context

    def get(self, request, *args, **kwargs):
        return self.render_to_response(self.get_context_data())

    def post(self, request, *args, **kwargs):
        form = UserCreateForm(request.POST)
        if form.is_valid():
            user = form.save()
            sync_staff_flags(user)
            user.save()
            messages.success(request, f'Usuario "{user.display_name}" criado com sucesso.')
            return redirect(reverse("admin-users"))
        return self.render_to_response(self.get_context_data(form=form))


class AdminUserEditView(AdminRequiredMixin, TemplateView):
    template_name = "app/pages/admin_users_form.html"

    def get_user(self):
        return get_object_or_404(User, pk=self.kwargs["user_id"])

    def get_context_data(self, form=None, target_user=None, **kwargs):
        context = super().get_context_data(**kwargs)
        target_user = target_user or self.get_user()
        context.update(
            _admin_base_context(
                self.request.user,
                page_title=f"Editar {target_user.display_name} | Administrador",
                topbar_title="Editar usuario",
            )
        )
        context["form"] = form or UserEditForm(instance=target_user)
        context["form_action"] = reverse("admin-user-edit", args=[target_user.pk])
        context["form_title"] = f"Editar: {target_user.display_name}"
        context["form_submit_label"] = "Salvar alteracoes"
        context["target_user"] = target_user
        context["is_create"] = False
        return context

    def get(self, request, *args, **kwargs):
        return self.render_to_response(self.get_context_data())

    def post(self, request, *args, **kwargs):
        target_user = self.get_user()
        form = UserEditForm(request.POST, instance=target_user)
        if form.is_valid():
            user = form.save()
            sync_staff_flags(user)
            user.save()
            messages.success(request, f'Usuario "{user.display_name}" atualizado com sucesso.')
            return redirect(reverse("admin-users"))
        return self.render_to_response(self.get_context_data(form=form, target_user=target_user))


# ─── SETORES ───────────────────────────────────────────────────────────────────

class AdminSectorsListView(AdminRequiredMixin, TemplateView):
    template_name = "app/pages/admin_sectors_list.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        sectors = Sector.objects.prefetch_related("members").order_by("sort_order", "name")
        context.update(
            _admin_base_context(
                self.request.user,
                page_title="Setores | Administrador",
                topbar_title="Setores",
            )
        )
        context["sectors"] = [
            {
                "id": s.pk,
                "name": s.name,
                "description": s.description,
                "is_active": s.is_active,
                "sort_order": s.sort_order,
                "member_count": s.members.filter(is_active=True).count(),
                "edit_url": reverse("admin-sector-edit", args=[s.pk]),
            }
            for s in sectors
        ]
        context["admin_sector_create_url"] = reverse("admin-sector-create")
        return context


class AdminSectorCreateView(AdminRequiredMixin, TemplateView):
    template_name = "app/pages/admin_sectors_form.html"

    def get_context_data(self, form=None, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            _admin_base_context(
                self.request.user,
                page_title="Criar setor | Administrador",
                topbar_title="Novo setor",
            )
        )
        context["form"] = form or SectorForm()
        context["form_action"] = reverse("admin-sector-create")
        context["form_title"] = "Criar setor"
        context["form_submit_label"] = "Criar setor"
        return context

    def get(self, request, *args, **kwargs):
        return self.render_to_response(self.get_context_data())

    def post(self, request, *args, **kwargs):
        form = SectorForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, f'Setor "{form.cleaned_data["name"]}" criado com sucesso.')
            return redirect(reverse("admin-sectors"))
        return self.render_to_response(self.get_context_data(form=form))


class AdminSectorEditView(AdminRequiredMixin, TemplateView):
    template_name = "app/pages/admin_sectors_form.html"

    def get_sector(self):
        return get_object_or_404(Sector, pk=self.kwargs["sector_id"])

    def get_context_data(self, form=None, sector=None, **kwargs):
        context = super().get_context_data(**kwargs)
        sector = sector or self.get_sector()
        context.update(
            _admin_base_context(
                self.request.user,
                page_title=f"Editar {sector.name} | Administrador",
                topbar_title="Editar setor",
            )
        )
        context["form"] = form or SectorForm(instance=sector)
        context["form_action"] = reverse("admin-sector-edit", args=[sector.pk])
        context["form_title"] = f"Editar: {sector.name}"
        context["form_submit_label"] = "Salvar alteracoes"
        context["sector"] = sector
        return context

    def get(self, request, *args, **kwargs):
        return self.render_to_response(self.get_context_data())

    def post(self, request, *args, **kwargs):
        sector = self.get_sector()
        form = SectorForm(request.POST, instance=sector)
        if form.is_valid():
            form.save()
            messages.success(request, f'Setor "{sector.name}" atualizado com sucesso.')
            return redirect(reverse("admin-sectors"))
        return self.render_to_response(self.get_context_data(form=form, sector=sector))


# ─── PASTAS DE DOCUMENTOS ──────────────────────────────────────────────────────

def _build_folder_tree_for_admin(folders):
    """Constrói lista flat com nível de profundidade para exibição na listagem."""
    by_parent = {}
    for f in folders:
        key = f.parent_id or 0
        by_parent.setdefault(key, []).append(f)

    result = []

    def walk(parent_id, depth):
        for folder in by_parent.get(parent_id, []):
            result.append({"folder": folder, "depth": depth})
            walk(folder.pk, depth + 1)

    walk(0, 0)
    return result


class AdminFoldersListView(AdminRequiredMixin, TemplateView):
    template_name = "app/pages/admin_folders_list.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        all_folders = list(
            DocumentFolder.objects.select_related("parent").order_by("sort_order", "name")
        )
        context.update(
            _admin_base_context(
                self.request.user,
                page_title="Pastas de documentos | Administrador",
                topbar_title="Pastas de documentos",
            )
        )
        context["folder_tree"] = _build_folder_tree_for_admin(all_folders)
        context["admin_folder_create_url"] = reverse("admin-folder-create")
        context["total"] = len(all_folders)
        return context


class AdminFolderCreateView(AdminRequiredMixin, TemplateView):
    template_name = "app/pages/admin_folders_form.html"

    def _is_root_mode(self):
        return self.request.GET.get("root") == "1"

    def get_context_data(self, form=None, **kwargs):
        context = super().get_context_data(**kwargs)
        is_root = self._is_root_mode()
        context.update(
            _admin_base_context(
                self.request.user,
                page_title="Criar pasta | Administrador",
                topbar_title="Nova pasta raiz" if is_root else "Nova subpasta",
            )
        )
        context["form"] = form or DocumentFolderForm()
        context["form_action"] = reverse("admin-folder-create") + ("?root=1" if is_root else "")
        context["form_title"] = "Criar pasta pai" if is_root else "Criar subpasta"
        context["form_submit_label"] = "Criar pasta"
        context["is_root"] = is_root
        return context

    def get(self, request, *args, **kwargs):
        is_root = request.GET.get("root") == "1"
        initial = {}
        if not is_root:
            parent_id = request.GET.get("parent")
            if parent_id:
                try:
                    initial["parent"] = DocumentFolder.objects.get(pk=parent_id)
                except DocumentFolder.DoesNotExist:
                    pass
        return self.render_to_response(self.get_context_data(form=DocumentFolderForm(initial=initial)))

    def post(self, request, *args, **kwargs):
        form = DocumentFolderForm(request.POST)
        if form.is_valid():
            folder = form.save()
            messages.success(request, f'Pasta "{folder.name}" criada com sucesso.')
            return redirect(reverse("admin-folders"))
        return self.render_to_response(self.get_context_data(form=form))


class AdminFolderEditView(AdminRequiredMixin, TemplateView):
    template_name = "app/pages/admin_folders_form.html"

    def get_folder(self):
        return get_object_or_404(DocumentFolder, pk=self.kwargs["folder_id"])

    def get_context_data(self, form=None, folder=None, **kwargs):
        context = super().get_context_data(**kwargs)
        folder = folder or self.get_folder()
        context.update(
            _admin_base_context(
                self.request.user,
                page_title=f"Editar {folder.name} | Administrador",
                topbar_title="Editar pasta",
            )
        )
        context["form"] = form or DocumentFolderForm(instance=folder)
        context["form_action"] = reverse("admin-folder-edit", args=[folder.pk])
        context["form_title"] = f"Editar: {folder.name}"
        context["form_submit_label"] = "Salvar alteracoes"
        context["folder"] = folder
        return context

    def get(self, request, *args, **kwargs):
        return self.render_to_response(self.get_context_data())

    def post(self, request, *args, **kwargs):
        folder = self.get_folder()
        form = DocumentFolderForm(request.POST, instance=folder)
        if form.is_valid():
            form.save()
            messages.success(request, f'Pasta "{folder.name}" atualizada com sucesso.')
            return redirect(reverse("admin-folders"))
        return self.render_to_response(self.get_context_data(form=form, folder=folder))
