from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views.generic import TemplateView

from apps.accounts.models import UserRole
from apps.accounts.views import build_navigation_sections
from apps.forms.input_forms import FIELD_TYPE_CHOICES, FormMetaForm
from apps.forms.models import Form, FormFieldType, FormStatus
from apps.forms.selectors import (
    build_published_forms_tree_nodes,
    get_form_with_fields,
    list_gestao_forms,
    list_form_responses,
    list_published_forms_for_user,
    serialize_gestao_forms,
    user_has_responded,
)
from apps.forms.services import (
    create_form,
    publish_form,
    replace_form_fields,
    submit_form_response,
    unpublish_form,
    update_form_draft,
)


def _base_ctx(user, *, active_route, page_title, topbar_title):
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
        "gestao_active_sub": "forms",
    }


class GestaoRequiredMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if request.user.role == UserRole.USER_FINAL:
            raise PermissionDenied("Usuarios finais nao podem acessar a gestao de formularios.")
        return super().dispatch(request, *args, **kwargs)


# ─── GESTÃO DE FORMULÁRIOS ─────────────────────────────────────────────────────

class GestaoFormsListView(GestaoRequiredMixin, TemplateView):
    template_name = "app/pages/gestao_forms_list.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(_base_ctx(
            self.request.user,
            active_route="gestao",
            page_title="Formularios | Gestao",
            topbar_title="Gestao",
        ))
        context["forms"] = serialize_gestao_forms(list_gestao_forms())
        context["gestao_form_create_url"] = reverse("gestao-form-create")
        context["gestao_forms_url"] = reverse("gestao-forms")
        return context


class GestaoFormCreateView(GestaoRequiredMixin, TemplateView):
    template_name = "app/pages/gestao_form_editor.html"

    def get_context_data(self, meta_form=None, field_errors=None, posted_fields=None, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(_base_ctx(
            self.request.user,
            active_route="gestao",
            page_title="Criar formulario | Gestao",
            topbar_title="Gestao",
        ))
        context["meta_form"] = meta_form or FormMetaForm()
        context["field_type_choices"] = FIELD_TYPE_CHOICES
        context["form_action"] = reverse("gestao-form-create")
        context["form_title"] = "Criar formulario"
        context["field_errors"] = field_errors or []
        context["posted_fields"] = posted_fields or []
        context["gestao_forms_url"] = reverse("gestao-forms")
        context["is_edit"] = False
        return context

    def get(self, request, *args, **kwargs):
        return self.render_to_response(self.get_context_data())

    def post(self, request, *args, **kwargs):
        meta_form = FormMetaForm(request.POST)
        fields_data, field_errors, posted_fields = _parse_fields_from_post(request.POST)

        if not meta_form.is_valid() or field_errors:
            return self.render_to_response(
                self.get_context_data(
                    meta_form=meta_form,
                    field_errors=field_errors,
                    posted_fields=posted_fields,
                )
            )
        try:
            form = create_form(
                title=meta_form.cleaned_data["title"],
                description=meta_form.cleaned_data.get("description", ""),
                sector=meta_form.cleaned_data.get("sector"),
                folder=meta_form.cleaned_data.get("folder"),
                allow_multiple_responses=meta_form.cleaned_data.get("allow_multiple_responses", False),
                access_groups=meta_form.cleaned_data.get("access_groups"),
                created_by=request.user,
            )
            replace_form_fields(form=form, fields_data=fields_data)
        except (ValidationError, PermissionDenied) as exc:
            messages.error(request, str(exc))
            return self.render_to_response(
                self.get_context_data(meta_form=meta_form, posted_fields=posted_fields)
            )
        messages.success(request, f'Formulario "{form.title}" criado como rascunho.')
        return redirect(reverse("gestao-forms"))


class GestaoFormEditView(GestaoRequiredMixin, TemplateView):
    template_name = "app/pages/gestao_form_editor.html"

    def get_form_obj(self):
        return get_object_or_404(Form, pk=self.kwargs["form_id"], status=FormStatus.DRAFT)

    def get_context_data(self, meta_form=None, field_errors=None, posted_fields=None, form_obj=None, **kwargs):
        context = super().get_context_data(**kwargs)
        form_obj = form_obj or self.get_form_obj()
        existing_fields = [
            {
                "label": f.label,
                "field_type": f.field_type,
                "is_required": f.is_required,
                "options_text": "\n".join(f.options),
            }
            for f in form_obj.fields.all()
        ]
        context.update(_base_ctx(
            self.request.user,
            active_route="gestao",
            page_title=f"Editar {form_obj.title} | Gestao",
            topbar_title="Gestao",
        ))
        context["meta_form"] = meta_form or FormMetaForm(instance=form_obj, initial={
            "title": form_obj.title,
            "description": form_obj.description,
            "folder": form_obj.folder_id,
            "allow_multiple_responses": form_obj.allow_multiple_responses,
        })
        context["field_type_choices"] = FIELD_TYPE_CHOICES
        context["form_action"] = reverse("gestao-form-edit", args=[form_obj.pk])
        context["form_title"] = f"Editar: {form_obj.title}"
        context["field_errors"] = field_errors or []
        context["posted_fields"] = posted_fields if posted_fields is not None else existing_fields
        context["gestao_forms_url"] = reverse("gestao-forms")
        context["form_obj"] = form_obj
        context["is_edit"] = True
        context["publish_url"] = reverse("gestao-form-publish", args=[form_obj.pk])
        return context

    def get(self, request, *args, **kwargs):
        return self.render_to_response(self.get_context_data())

    def post(self, request, *args, **kwargs):
        form_obj = self.get_form_obj()
        meta_form = FormMetaForm(request.POST, instance=form_obj)
        fields_data, field_errors, posted_fields = _parse_fields_from_post(request.POST)

        if not meta_form.is_valid() or field_errors:
            return self.render_to_response(
                self.get_context_data(
                    meta_form=meta_form,
                    form_obj=form_obj,
                    field_errors=field_errors,
                    posted_fields=posted_fields,
                )
            )
        try:
            update_form_draft(
                form=form_obj,
                title=meta_form.cleaned_data["title"],
                description=meta_form.cleaned_data.get("description", ""),
                folder=meta_form.cleaned_data.get("folder"),
                allow_multiple_responses=meta_form.cleaned_data.get("allow_multiple_responses", False),
                access_groups=meta_form.cleaned_data.get("access_groups"),
                updated_by=request.user,
            )
            replace_form_fields(form=form_obj, fields_data=fields_data)
        except (ValidationError, PermissionDenied) as exc:
            messages.error(request, str(exc))
            return self.render_to_response(
                self.get_context_data(meta_form=meta_form, form_obj=form_obj, posted_fields=posted_fields)
            )
        messages.success(request, f'Formulario "{form_obj.title}" atualizado.')
        return redirect(reverse("gestao-forms"))


class GestaoFormPublishView(GestaoRequiredMixin, TemplateView):
    def post(self, request, *args, **kwargs):
        form_obj = get_object_or_404(Form, pk=kwargs["form_id"])
        try:
            if form_obj.status == FormStatus.PUBLISHED:
                unpublish_form(form=form_obj, unpublished_by=request.user)
                messages.success(request, f'Formulario "{form_obj.title}" retornou para rascunho.')
            else:
                publish_form(form=form_obj, published_by=request.user)
                messages.success(request, f'Formulario "{form_obj.title}" publicado com sucesso.')
        except (ValidationError, PermissionDenied) as exc:
            messages.error(request, str(exc))
        return redirect(reverse("gestao-forms"))


class GestaoFormResponsesView(GestaoRequiredMixin, TemplateView):
    template_name = "app/pages/gestao_form_responses.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        form_obj = get_object_or_404(Form, pk=self.kwargs["form_id"])
        responses = list_form_responses(form_obj)
        fields = list(form_obj.fields.order_by("sort_order"))
        context.update(_base_ctx(
            self.request.user,
            active_route="gestao",
            page_title=f"Respostas: {form_obj.title} | Gestao",
            topbar_title="Gestao",
        ))
        context["form_obj"] = form_obj
        context["fields"] = fields
        context["responses"] = [
            {
                "id": r.pk,
                "user_name": r.responded_by.display_name,
                "responded_at": r.responded_at,
                "answers": {
                    str(a.field_id): a.value
                    for a in r.answers.all()
                },
            }
            for r in responses
        ]
        context["gestao_forms_url"] = reverse("gestao-forms")
        return context


# ─── MÓDULO FORMULÁRIO (USUÁRIO) ───────────────────────────────────────────────

class FormsHomeView(LoginRequiredMixin, TemplateView):
    template_name = "app/pages/forms_home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        form_tree = build_published_forms_tree_nodes(user=user)
        selected_key = form_tree[0]["key"] if form_tree else ""
        context.update(_base_ctx(
            user,
            active_route="forms",
            page_title="Formularios | DocControl",
            topbar_title="Formularios",
        ))
        context["form_tree"] = form_tree
        context["selected_tree_key"] = selected_key
        return context


class FormDetailView(LoginRequiredMixin, TemplateView):
    template_name = "app/pages/form_detail.html"

    def get_form_obj(self):
        return get_form_with_fields(self.kwargs["slug"])

    def _get_from_document(self):
        """Retorna o slug do documento de origem (se veio de um documento)."""
        return self.request.GET.get("from_document") or self.request.POST.get("from_document", "")

    def get_context_data(self, form_obj=None, response_errors=None, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        form_obj = form_obj or self.get_form_obj()
        already_responded = user_has_responded(form_obj, user)
        from_document = self._get_from_document()

        # URL de submit inclui from_document como query param para manter o contexto
        submit_url = reverse("form-detail", args=[form_obj.slug])
        if from_document:
            submit_url += f"?from_document={from_document}"

        context.update(_base_ctx(
            user,
            active_route="forms",
            page_title=f"{form_obj.title} | Formularios",
            topbar_title="Formularios",
        ))
        context["form_obj"] = form_obj
        context["fields"] = list(form_obj.fields.order_by("sort_order"))
        context["already_responded"] = already_responded and not form_obj.allow_multiple_responses
        context["can_respond"] = not already_responded or form_obj.allow_multiple_responses
        context["response_errors"] = response_errors or []
        context["form_submit_url"] = submit_url
        context["forms_home_url"] = reverse("forms-home")
        context["from_document"] = from_document
        return context

    def get(self, request, *args, **kwargs):
        return self.render_to_response(self.get_context_data())

    def post(self, request, *args, **kwargs):
        form_obj = self.get_form_obj()
        answers = {
            key.removeprefix("answer_"): value
            for key, value in request.POST.items()
            if key.startswith("answer_")
        }
        from_document = self._get_from_document()
        try:
            submit_form_response(form=form_obj, user=request.user, answers=answers)
        except ValidationError as exc:
            return self.render_to_response(
                self.get_context_data(form_obj=form_obj, response_errors=exc.messages)
            )

        # Se veio de um documento, redireciona de volta para ele
        if from_document:
            messages.success(request, "Formulario respondido com sucesso. Sua leitura foi confirmada.")
            return redirect(reverse("document-public-reader", args=[from_document]))

        messages.success(request, "Sua resposta foi registrada com sucesso.")
        return redirect(reverse("forms-home"))


# ─── Helpers ───────────────────────────────────────────────────────────────────

def _parse_fields_from_post(post_data):
    """Extrai campos do formulário a partir dos dados POST indexados."""
    fields_data = []
    errors = []
    posted = []

    index = 0
    while True:
        label = post_data.get(f"field_label_{index}", "").strip()
        if not label and f"field_label_{index}" not in post_data:
            break
        field_type = post_data.get(f"field_type_{index}", "").strip()
        is_required = f"field_required_{index}" in post_data
        options_raw = post_data.get(f"field_options_{index}", "").strip()
        options = [o.strip() for o in options_raw.splitlines() if o.strip()]

        posted.append({
            "label": label,
            "field_type": field_type,
            "is_required": is_required,
            "options_text": options_raw,
        })

        if not label:
            errors.append(f"Campo {index + 1}: o texto da pergunta nao pode ficar em branco.")
        elif not field_type:
            errors.append(f'Campo "{label}": selecione um tipo.')
        elif field_type in {FormFieldType.SINGLE_CHOICE, FormFieldType.MULTIPLE_CHOICE} and not options:
            errors.append(f'Campo "{label}": adicione pelo menos uma opcao.')
        else:
            fields_data.append({
                "label": label,
                "field_type": field_type,
                "is_required": is_required,
                "options": options,
            })
        index += 1

    return fields_data, errors, posted
