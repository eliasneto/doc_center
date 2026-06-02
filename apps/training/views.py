from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views.generic import TemplateView

from apps.accounts.models import UserRole
from apps.accounts.views import build_navigation_sections
from apps.training.input_forms import MODULE_TYPE_CHOICES, TrainingMetaForm
from apps.training.models import Training, TrainingModule, TrainingStatus
from apps.training.selectors import (
    build_published_trainings_tree_nodes,
    get_completed_module_ids,
    get_enrollment,
    get_training_progress_report,
    get_training_with_modules,
    list_gestao_trainings,
    list_published_trainings_for_user,
    serialize_gestao_trainings,
)
from apps.training.services import (
    create_training,
    enroll_user,
    mark_module_complete,
    publish_training,
    replace_training_modules,
    unpublish_training,
    update_training_draft,
)


def _base_ctx(user, *, active_route, page_title, topbar_title, gestao_active_sub="training"):
    return {
        "page_title": page_title,
        "topbar_eyebrow": "Area autenticada",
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
        "gestao_active_sub": gestao_active_sub,
    }


class GestaoRequiredMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if request.user.role == UserRole.USER_FINAL:
            raise PermissionDenied("Usuarios finais nao podem acessar a gestao de treinamentos.")
        return super().dispatch(request, *args, **kwargs)


# ─── GESTÃO DE TREINAMENTOS ────────────────────────────────────────────────────

class GestaoTrainingsListView(GestaoRequiredMixin, TemplateView):
    template_name = "app/pages/gestao_trainings_list.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(_base_ctx(self.request.user, active_route="gestao",
            page_title="Treinamentos | Gestao", topbar_title="Gestao"))
        context["trainings"] = serialize_gestao_trainings(list_gestao_trainings())
        context["gestao_training_create_url"] = reverse("gestao-training-create")
        context["gestao_trainings_url"] = reverse("gestao-trainings")
        return context


class GestaoTrainingCreateView(GestaoRequiredMixin, TemplateView):
    template_name = "app/pages/gestao_training_editor.html"

    def get_context_data(self, meta_form=None, module_errors=None, posted_modules=None, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(_base_ctx(self.request.user, active_route="gestao",
            page_title="Criar treinamento | Gestao", topbar_title="Gestao"))
        context["meta_form"] = meta_form or TrainingMetaForm()
        context["module_type_choices"] = MODULE_TYPE_CHOICES
        context["form_action"] = reverse("gestao-training-create")
        context["form_title"] = "Criar treinamento"
        context["module_errors"] = module_errors or []
        context["posted_modules"] = posted_modules or []
        context["gestao_trainings_url"] = reverse("gestao-trainings")
        context["is_edit"] = False
        return context

    def get(self, request, *args, **kwargs):
        return self.render_to_response(self.get_context_data())

    def post(self, request, *args, **kwargs):
        meta_form = TrainingMetaForm(request.POST)
        modules_data, module_errors, posted_modules = _parse_modules_from_post(request.POST)
        if not meta_form.is_valid() or module_errors:
            return self.render_to_response(self.get_context_data(
                meta_form=meta_form, module_errors=module_errors, posted_modules=posted_modules))
        try:
            training = create_training(
                title=meta_form.cleaned_data["title"],
                description=meta_form.cleaned_data.get("description", ""),
                sector=meta_form.cleaned_data.get("sector"),
                folder=meta_form.cleaned_data.get("folder"),
                estimated_duration_minutes=meta_form.cleaned_data.get("estimated_duration_minutes") or 0,
                access_groups=meta_form.cleaned_data.get("access_groups"),
                created_by=request.user,
            )
            replace_training_modules(training=training, modules_data=modules_data)
        except (ValidationError, PermissionDenied) as exc:
            messages.error(request, str(exc))
            return self.render_to_response(self.get_context_data(meta_form=meta_form, posted_modules=posted_modules))
        messages.success(request, f'Treinamento "{training.title}" criado como rascunho.')
        return redirect(reverse("gestao-trainings"))


class GestaoTrainingEditView(GestaoRequiredMixin, TemplateView):
    template_name = "app/pages/gestao_training_editor.html"

    def get_training_obj(self):
        return get_object_or_404(Training, pk=self.kwargs["training_id"], status=TrainingStatus.DRAFT)

    def get_context_data(self, meta_form=None, module_errors=None, posted_modules=None, training_obj=None, **kwargs):
        context = super().get_context_data(**kwargs)
        training_obj = training_obj or self.get_training_obj()
        existing_modules = [
            {"title": m.title, "content_type": m.content_type, "content": m.content}
            for m in training_obj.modules.all()
        ]
        context.update(_base_ctx(self.request.user, active_route="gestao",
            page_title=f"Editar {training_obj.title} | Gestao", topbar_title="Gestao"))
        context["meta_form"] = meta_form or TrainingMetaForm(instance=training_obj, initial={
            "title": training_obj.title,
            "description": training_obj.description,
            "folder": training_obj.folder_id,
            "estimated_duration_minutes": training_obj.estimated_duration_minutes,
        })
        context["module_type_choices"] = MODULE_TYPE_CHOICES
        context["form_action"] = reverse("gestao-training-edit", args=[training_obj.pk])
        context["form_title"] = f"Editar: {training_obj.title}"
        context["module_errors"] = module_errors or []
        context["posted_modules"] = posted_modules if posted_modules is not None else existing_modules
        context["gestao_trainings_url"] = reverse("gestao-trainings")
        context["training_obj"] = training_obj
        context["is_edit"] = True
        context["publish_url"] = reverse("gestao-training-publish", args=[training_obj.pk])
        return context

    def get(self, request, *args, **kwargs):
        return self.render_to_response(self.get_context_data())

    def post(self, request, *args, **kwargs):
        training_obj = self.get_training_obj()
        meta_form = TrainingMetaForm(request.POST, instance=training_obj)
        modules_data, module_errors, posted_modules = _parse_modules_from_post(request.POST)
        if not meta_form.is_valid() or module_errors:
            return self.render_to_response(self.get_context_data(
                meta_form=meta_form, training_obj=training_obj,
                module_errors=module_errors, posted_modules=posted_modules))
        try:
            update_training_draft(
                training=training_obj,
                title=meta_form.cleaned_data["title"],
                description=meta_form.cleaned_data.get("description", ""),
                folder=meta_form.cleaned_data.get("folder"),
                estimated_duration_minutes=meta_form.cleaned_data.get("estimated_duration_minutes") or 0,
                access_groups=meta_form.cleaned_data.get("access_groups"),
                updated_by=request.user,
            )
            replace_training_modules(training=training_obj, modules_data=modules_data)
        except (ValidationError, PermissionDenied) as exc:
            messages.error(request, str(exc))
            return self.render_to_response(self.get_context_data(meta_form=meta_form, training_obj=training_obj, posted_modules=posted_modules))
        messages.success(request, f'Treinamento "{training_obj.title}" atualizado.')
        return redirect(reverse("gestao-trainings"))


class GestaoTrainingPublishView(GestaoRequiredMixin, TemplateView):
    def post(self, request, *args, **kwargs):
        training_obj = get_object_or_404(Training, pk=kwargs["training_id"])
        try:
            if training_obj.status == TrainingStatus.PUBLISHED:
                unpublish_training(training=training_obj, unpublished_by=request.user)
                messages.success(request, f'Treinamento "{training_obj.title}" retornou para rascunho.')
            else:
                publish_training(training=training_obj, published_by=request.user)
                messages.success(request, f'Treinamento "{training_obj.title}" publicado com sucesso.')
        except (ValidationError, PermissionDenied) as exc:
            messages.error(request, str(exc))
        return redirect(reverse("gestao-trainings"))


class GestaoTrainingProgressView(GestaoRequiredMixin, TemplateView):
    template_name = "app/pages/gestao_training_progress.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        training_obj = get_object_or_404(Training, pk=self.kwargs["training_id"])
        report = get_training_progress_report(training_obj)
        context.update(_base_ctx(self.request.user, active_route="gestao",
            page_title=f"Progresso: {training_obj.title} | Gestao", topbar_title="Gestao"))
        context.update(report)
        context["gestao_trainings_url"] = reverse("gestao-trainings")
        return context


# ─── MÓDULO TREINAMENTO (USUÁRIO) ──────────────────────────────────────────────

class TrainingHomeView(LoginRequiredMixin, TemplateView):
    template_name = "app/pages/training_home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        training_tree = build_published_trainings_tree_nodes(user=user)
        selected_key = training_tree[0]["key"] if training_tree else ""
        context.update(_base_ctx(user, active_route="training", gestao_active_sub="",
            page_title="Treinamentos | DocControl", topbar_title="Treinamentos"))
        context["training_tree"] = training_tree
        context["selected_tree_key"] = selected_key
        return context


class TrainingDetailView(LoginRequiredMixin, TemplateView):
    template_name = "app/pages/training_detail.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        training_obj = get_training_with_modules(self.kwargs["slug"])
        enrollment = get_enrollment(training_obj, user)
        completed_ids = get_completed_module_ids(enrollment)
        modules = list(training_obj.modules.order_by("sort_order"))
        context.update(_base_ctx(user, active_route="training", gestao_active_sub="",
            page_title=f"{training_obj.title} | Treinamentos", topbar_title="Treinamentos"))
        context["training_obj"] = training_obj
        context["enrollment"] = enrollment
        context["modules"] = [
            {
                "id": m.pk,
                "title": m.title,
                "content_type": m.content_type,
                "sort_order": m.sort_order,
                "is_complete": m.pk in completed_ids,
                "module_url": reverse("training-module", args=[training_obj.slug, m.pk]),
            }
            for m in modules
        ]
        context["progress_percent"] = enrollment.progress_percent if enrollment else 0
        context["is_complete"] = enrollment.is_complete if enrollment else False
        context["training_home_url"] = reverse("training-home")
        return context


class TrainingModuleView(LoginRequiredMixin, TemplateView):
    template_name = "app/pages/training_module.html"

    def _get_objects(self):
        training_obj = get_training_with_modules(self.kwargs["slug"])
        module = get_object_or_404(TrainingModule, pk=self.kwargs["module_id"], training=training_obj)
        return training_obj, module

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        training_obj, module = self._get_objects()
        enrollment = get_enrollment(training_obj, user)
        completed_ids = get_completed_module_ids(enrollment)
        modules = list(training_obj.modules.order_by("sort_order"))
        current_index = next((i for i, m in enumerate(modules) if m.pk == module.pk), 0)
        prev_module = modules[current_index - 1] if current_index > 0 else None
        next_module = modules[current_index + 1] if current_index < len(modules) - 1 else None
        context.update(_base_ctx(user, active_route="training", gestao_active_sub="",
            page_title=f"{module.title} | {training_obj.title}", topbar_title="Treinamentos"))
        context["training_obj"] = training_obj
        context["module"] = module
        context["is_complete"] = module.pk in completed_ids
        context["prev_module_url"] = reverse("training-module", args=[training_obj.slug, prev_module.pk]) if prev_module else None
        context["next_module_url"] = reverse("training-module", args=[training_obj.slug, next_module.pk]) if next_module else None
        context["training_detail_url"] = reverse("training-detail", args=[training_obj.slug])
        context["mark_complete_url"] = reverse("training-module-complete", args=[training_obj.slug, module.pk])
        context["modules"] = [
            {"id": m.pk, "title": m.title, "is_complete": m.pk in completed_ids,
             "url": reverse("training-module", args=[training_obj.slug, m.pk])}
            for m in modules
        ]
        context["progress_percent"] = enrollment.progress_percent if enrollment else 0
        return context

    def get(self, request, *args, **kwargs):
        training_obj, module = self._get_objects()
        enrollment = enroll_user(training=training_obj, user=request.user)
        return self.render_to_response(self.get_context_data())


class TrainingModuleCompleteView(LoginRequiredMixin, TemplateView):
    def post(self, request, *args, **kwargs):
        training_obj = get_training_with_modules(kwargs["slug"])
        module = get_object_or_404(TrainingModule, pk=kwargs["module_id"], training=training_obj)
        enrollment = enroll_user(training=training_obj, user=request.user)
        mark_module_complete(enrollment=enrollment, module=module)
        modules = list(training_obj.modules.order_by("sort_order"))
        current_index = next((i for i, m in enumerate(modules) if m.pk == module.pk), 0)
        if current_index < len(modules) - 1:
            next_module = modules[current_index + 1]
            return redirect(reverse("training-module", args=[training_obj.slug, next_module.pk]))
        messages.success(request, f'Voce concluiu o treinamento "{training_obj.title}"!')
        return redirect(reverse("training-detail", args=[training_obj.slug]))


# ─── Helpers ───────────────────────────────────────────────────────────────────

def _parse_modules_from_post(post_data):
    modules_data = []
    errors = []
    posted = []
    index = 0
    while True:
        title = post_data.get(f"module_title_{index}", "").strip()
        if not title and f"module_title_{index}" not in post_data:
            break
        content_type = post_data.get(f"module_type_{index}", "").strip()
        content = post_data.get(f"module_content_{index}", "").strip()
        posted.append({"title": title, "content_type": content_type, "content": content})
        if not title:
            errors.append(f"Modulo {index + 1}: o titulo nao pode ficar em branco.")
        elif not content_type:
            errors.append(f'Modulo "{title}": selecione o tipo de conteudo.')
        elif not content:
            errors.append(f'Modulo "{title}": adicione o conteudo.')
        else:
            modules_data.append({"title": title, "content_type": content_type, "content": content})
        index += 1
    return modules_data, errors, posted
