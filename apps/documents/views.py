from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import get_object_or_404, redirect
from django.http import JsonResponse
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import FormView, TemplateView

from apps.accounts.views import build_navigation_sections
from apps.accounts.models import UserRole
from apps.documents.forms import SystemManagerDocumentForm
from apps.documents.selectors import (
    build_published_documents_tree_nodes,
    build_system_manager_document_tree_nodes,
    get_acceptance_record,
    list_document_acceptances,
    list_system_manager_document_filter_options,
    serialize_system_manager_linkable_documents,
    serialize_system_manager_documents,
    user_has_accepted_current_version,
)
from apps.documents.services import (
    accept_document,
    approve_publication,
    approve_unpublish,
    create_document,
    request_publication,
    request_unpublish,
    store_editor_attachment,
    update_document_draft,
)
from apps.documents.models import Document, DocumentStatus


class DocumentsTreeView(LoginRequiredMixin, TemplateView):
    template_name = "app/pages/documents_tree.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        document_tree = build_published_documents_tree_nodes(user=user)
        selected_tree_key = document_tree[0]["key"] if document_tree else ""
        context.update(
            {
                "page_title": "Documentos | DocControl",
                "topbar_eyebrow": "Area autenticada",
                "topbar_title": "Modulo de Documentos",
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
                "logout_url": "/logout/",
                "navigation_sections": build_navigation_sections(user),
                "active_route": "documents",
                "documents_eyebrow": "Modulo Documentos",
                "documents_title": "Arvore de documentos publicados",
                "documents_subtitle": (
                    "Explore os conteudos publicados por pasta e subpasta "
                    "sem sair da area autenticada."
                ),
                "documents_badge_primary": "Arvore publicada",
                "documents_badge_secondary": "Consulta interna",
                "documents_summary_label": "Pastas e documentos publicados",
                "document_tree": document_tree,
                "selected_tree_key": selected_tree_key,
            }
        )
        return context


class SystemManagerDocumentsAccessMixin(LoginRequiredMixin):
    allowed_roles = {
        UserRole.OPERATOR,
        UserRole.ANALYST,
        UserRole.ADMINISTRATOR,
    }

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if request.user.role not in self.allowed_roles:
            raise PermissionDenied("O usuario final nao pode acessar o gerenciador interno de documentos.")
        return super().dispatch(request, *args, **kwargs)


DOCUMENT_COLOR_PALETTE = [
    {"hex": "#ef4444", "name": "Vermelho"},
    {"hex": "#f97316", "name": "Laranja"},
    {"hex": "#eab308", "name": "Amarelo"},
    {"hex": "#22c55e", "name": "Verde"},
    {"hex": "#14b8a6", "name": "Teal"},
    {"hex": "#3b82f6", "name": "Azul"},
    {"hex": "#6366f1", "name": "Indigo"},
    {"hex": "#a855f7", "name": "Roxo"},
    {"hex": "#ec4899", "name": "Rosa"},
    {"hex": "#6b7280", "name": "Cinza"},
    {"hex": "#0f172a", "name": "Preto"},
]


class GestaoDocumentEditorCreateView(SystemManagerDocumentsAccessMixin, TemplateView):
    """Tela standalone de criação de documento com todos os campos."""
    template_name = "app/pages/gestao_document_editor.html"

    def _base_ctx(self):
        user = self.request.user
        return {
            "page_title": "Criar documento | Gestao",
            "topbar_eyebrow": "Area autenticada",
            "topbar_title": "Gestao",
            "system_status_label": "Sistema online",
            "app_brand_primary": "doc",
            "app_brand_secondary": "control",
            "app_brand_accent": "secure",
            "app_product_name_one": "Gestao de",
            "app_product_name_two": "Documentos",
            "app_product_tagline": "Painel interno",
            "app_footer_note": "DocControl — plataforma interna de documentos",
            "current_user_name": user.display_name,
            "current_user_role": user.get_role_display(),
            "user_avatar_letter": user.display_name[:1].upper(),
            "logout_url": reverse("logout"),
            "navigation_sections": build_navigation_sections(user),
            "active_route": "gestao",
            "gestao_active_sub": "documents",
            "form_action": reverse("gestao-document-create"),
            "gestao_documents_url": reverse("system-manager-documents"),
            "attachment_upload_url": reverse("system-manager-document-attachment-upload"),
            "link_options_url": reverse("system-manager-document-link-options"),
            "form_title": "Criar documento",
            "color_palette": DOCUMENT_COLOR_PALETTE,
        }

    def get(self, request, *args, **kwargs):
        form = SystemManagerDocumentForm(user=request.user)
        ctx = self._base_ctx()
        ctx["form"] = form
        return self.render_to_response(ctx)

    def post(self, request, *args, **kwargs):
        form = SystemManagerDocumentForm(request.POST, user=request.user)
        if not form.is_valid():
            ctx = self._base_ctx()
            ctx["form"] = form
            return self.render_to_response(ctx)
        try:
            create_document(
                title=form.cleaned_data["title"],
                sector=form.cleaned_data.get("sector"),
                folder=form.cleaned_data.get("folder"),
                content=form.cleaned_data.get("content", ""),
                access_groups=form.cleaned_data.get("access_groups"),
                require_acceptance=form.cleaned_data.get("require_acceptance", False),
                linked_form=form.cleaned_data.get("linked_form"),
                document_code=form.cleaned_data.get("document_code", ""),
                description=form.cleaned_data.get("description", ""),
                tags=form.cleaned_data.get("tags", ""),
                expires_at=form.cleaned_data.get("expires_at"),
                review_at=form.cleaned_data.get("review_at"),
                created_by=request.user,
            )
        except (PermissionDenied, ValidationError) as exc:
            from django.contrib import messages as msg
            msg.error(request, str(exc))
            ctx = self._base_ctx()
            ctx["form"] = form
            return self.render_to_response(ctx)
        return redirect(reverse("system-manager-documents"))


class GestaoDocumentEditorEditView(SystemManagerDocumentsAccessMixin, TemplateView):
    """Tela standalone de edição de documento em rascunho."""
    template_name = "app/pages/gestao_document_editor.html"

    def _get_document(self, document_id):
        from apps.accounts.models import UserRole
        doc = get_object_or_404(Document, pk=document_id)
        user = self.request.user
        if user.role != UserRole.ADMINISTRATOR:
            user_group_ids = set(
                user.content_groups.filter(is_active=True).values_list("pk", flat=True)
            )
            doc_group_ids = set(doc.access_groups.values_list("pk", flat=True))
            if not (doc_group_ids & user_group_ids) and doc.created_by_id != user.pk:
                raise PermissionDenied("Voce nao tem acesso a este documento.")
        return doc

    def _base_ctx(self, document):
        user = self.request.user
        return {
            "page_title": "Editar documento | Gestao",
            "topbar_eyebrow": "Area autenticada",
            "topbar_title": "Gestao",
            "system_status_label": "Sistema online",
            "app_brand_primary": "doc",
            "app_brand_secondary": "control",
            "app_brand_accent": "secure",
            "app_product_name_one": "Gestao de",
            "app_product_name_two": "Documentos",
            "app_product_tagline": "Painel interno",
            "app_footer_note": "DocControl — plataforma interna de documentos",
            "current_user_name": user.display_name,
            "current_user_role": user.get_role_display(),
            "user_avatar_letter": user.display_name[:1].upper(),
            "logout_url": reverse("logout"),
            "navigation_sections": build_navigation_sections(user),
            "active_route": "gestao",
            "gestao_active_sub": "documents",
            "form_action": reverse("gestao-document-edit", args=[document.pk]),
            "gestao_documents_url": reverse("system-manager-documents"),
            "attachment_upload_url": reverse("system-manager-document-attachment-upload"),
            "link_options_url": reverse("system-manager-document-link-options"),
            "form_title": f"Editar: {document.title}",
            "editing_document": document,
            "color_palette": DOCUMENT_COLOR_PALETTE,
        }

    def get(self, request, document_id, *args, **kwargs):
        document = self._get_document(document_id)
        if document.status != DocumentStatus.DRAFT:
            from django.contrib import messages as msg
            msg.error(request, "Apenas documentos em rascunho podem ser editados por esta tela.")
            return redirect(reverse("system-manager-documents"))
        initial = {
            "title": document.title,
            "document_code": document.document_code,
            "description": document.description,
            "sector": document.sector,
            "folder": document.folder,
            "expires_at": document.expires_at,
            "review_at": document.review_at,
            "tags": document.tags,
            "access_groups": document.access_groups.all(),
            "require_acceptance": document.require_acceptance,
            "linked_form": document.linked_form,
            "content": document.current_content,
        }
        form = SystemManagerDocumentForm(user=request.user, initial=initial)
        ctx = self._base_ctx(document)
        ctx["form"] = form
        return self.render_to_response(ctx)

    def post(self, request, document_id, *args, **kwargs):
        document = self._get_document(document_id)
        if document.status != DocumentStatus.DRAFT:
            from django.contrib import messages as msg
            msg.error(request, "Apenas documentos em rascunho podem ser editados por esta tela.")
            return redirect(reverse("system-manager-documents"))
        form = SystemManagerDocumentForm(request.POST, user=request.user)
        if not form.is_valid():
            ctx = self._base_ctx(document)
            ctx["form"] = form
            return self.render_to_response(ctx)
        try:
            update_document_draft(
                document=document,
                title=form.cleaned_data["title"],
                sector=form.cleaned_data.get("sector"),
                folder=form.cleaned_data.get("folder"),
                content=form.cleaned_data.get("content", ""),
                access_groups=form.cleaned_data.get("access_groups"),
                require_acceptance=form.cleaned_data.get("require_acceptance", False),
                linked_form=form.cleaned_data.get("linked_form"),
                document_code=form.cleaned_data.get("document_code", ""),
                description=form.cleaned_data.get("description", ""),
                tags=form.cleaned_data.get("tags", ""),
                expires_at=form.cleaned_data.get("expires_at"),
                review_at=form.cleaned_data.get("review_at"),
                updated_by=request.user,
            )
        except (PermissionDenied, ValidationError) as exc:
            from django.contrib import messages as msg
            msg.error(request, str(exc))
            ctx = self._base_ctx(document)
            ctx["form"] = form
            return self.render_to_response(ctx)
        from django.contrib import messages as msg
        msg.success(request, "Documento atualizado com sucesso.")
        return redirect(reverse("system-manager-documents"))


class GestaoDocumentPreviewView(SystemManagerDocumentsAccessMixin, TemplateView):
    """Preview do conteúdo de um documento (qualquer status) para o gestor."""
    template_name = "app/pages/gestao_document_preview.html"

    def get_context_data(self, document_id, **kwargs):
        context = super().get_context_data(**kwargs)
        from apps.accounts.models import UserRole
        document = get_object_or_404(
            Document.objects.select_related("folder", "sector", "created_by", "updated_by"),
            pk=document_id,
        )
        user = self.request.user
        if user.role != UserRole.ADMINISTRATOR:
            user_group_ids = set(
                user.content_groups.filter(is_active=True).values_list("pk", flat=True)
            )
            doc_group_ids = set(document.access_groups.values_list("pk", flat=True))
            if not (doc_group_ids & user_group_ids) and document.created_by_id != user.pk:
                raise PermissionDenied("Voce nao tem acesso a este documento.")
        context.update({
            "page_title": f"Visualizar: {document.title} | Gestao",
            "topbar_eyebrow": "Area autenticada",
            "topbar_title": "Gestao",
            "system_status_label": "Sistema online",
            "app_brand_primary": "doc",
            "app_brand_secondary": "control",
            "app_brand_accent": "secure",
            "app_product_name_one": "Gestao de",
            "app_product_name_two": "Documentos",
            "app_product_tagline": "Painel interno",
            "app_footer_note": "DocControl — plataforma interna de documentos",
            "current_user_name": user.display_name,
            "current_user_role": user.get_role_display(),
            "user_avatar_letter": user.display_name[:1].upper(),
            "logout_url": reverse("logout"),
            "navigation_sections": build_navigation_sections(user),
            "active_route": "gestao",
            "gestao_active_sub": "documents",
            "document": document,
            "back_url": reverse("system-manager-documents"),
            "edit_url": (
                reverse("gestao-document-edit", args=[document.pk])
                if document.status == DocumentStatus.DRAFT
                else None
            ),
        })
        return context


class GestaoHomeView(SystemManagerDocumentsAccessMixin, TemplateView):
    """Landing page do módulo Gestão com os 3 CTAs de criação."""
    template_name = "app/pages/gestao_home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        from apps.accounts.models import UserRole
        from apps.documents.models import DocumentStatus
        from apps.documents.selectors import list_system_manager_documents
        from apps.forms.selectors import list_gestao_forms
        from apps.forms.models import FormStatus
        from apps.training.selectors import list_gestao_trainings
        from apps.training.models import TrainingStatus

        docs_qs = list_system_manager_documents(user=user)
        forms_qs = list_gestao_forms()
        trainings_qs = list_gestao_trainings()

        # Aplica filtro de grupo para não-admins em forms e trainings
        if user.role != UserRole.ADMINISTRATOR:
            from django.db.models import Q
            user_group_ids = list(
                user.content_groups.filter(is_active=True).values_list("pk", flat=True)
            )
            forms_qs = forms_qs.filter(
                Q(access_groups__pk__in=user_group_ids) | Q(created_by=user)
            ).distinct()
            trainings_qs = trainings_qs.filter(
                Q(access_groups__pk__in=user_group_ids) | Q(created_by=user)
            ).distinct()

        # Serializa os 3 tipos para o grid unificado
        gestao_items = []

        for d in docs_qs.select_related("folder", "created_by"):
            gestao_items.append({
                "type": "documento",
                "type_label": "Documento",
                "id": d.pk,
                "title": d.title,
                "status": d.status,
                "status_label": d.get_status_display(),
                "folder": d.folder.get_full_path() if d.folder_id else "",
                "created_by": d.created_by.display_name,
                "updated_at": d.updated_at,
                "edit_url": reverse("gestao-document-edit", args=[d.pk]) if d.status == DocumentStatus.DRAFT else None,
                "view_url": reverse("gestao-document-preview", args=[d.pk]),
            })

        for f in forms_qs:
            gestao_items.append({
                "type": "formulario",
                "type_label": "Formulario",
                "id": f.pk,
                "title": f.title,
                "status": f.status,
                "status_label": f.get_status_display(),
                "folder": f.folder.get_full_path() if f.folder_id else "",
                "created_by": f.created_by.display_name if f.created_by_id else "",
                "updated_at": f.updated_at,
                "edit_url": reverse("gestao-form-edit", args=[f.pk]) if f.status == FormStatus.DRAFT else None,
                "view_url": reverse("gestao-forms"),
            })

        for t in trainings_qs:
            gestao_items.append({
                "type": "treinamento",
                "type_label": "Treinamento",
                "id": t.pk,
                "title": t.title,
                "status": t.status,
                "status_label": t.get_status_display(),
                "folder": t.folder.get_full_path() if t.folder_id else "",
                "created_by": t.created_by.display_name if t.created_by_id else "",
                "updated_at": t.updated_at,
                "edit_url": reverse("gestao-training-edit", args=[t.pk]) if t.status == TrainingStatus.DRAFT else None,
                "view_url": reverse("gestao-trainings"),
            })

        # Ordena por updated_at decrescente
        gestao_items.sort(key=lambda x: x["updated_at"], reverse=True)

        context.update({
            "page_title": "Gestao | DocControl",
            "topbar_eyebrow": "Area autenticada",
            "topbar_title": "Gestao",
            "system_status_label": "Sistema online",
            "app_brand_primary": "doc",
            "app_brand_secondary": "control",
            "app_brand_accent": "secure",
            "app_product_name_one": "Gestao de",
            "app_product_name_two": "Documentos",
            "app_product_tagline": "Painel interno",
            "app_footer_note": "DocControl — plataforma interna de documentos",
            "current_user_name": user.display_name,
            "current_user_role": user.get_role_display(),
            "user_avatar_letter": user.display_name[:1].upper(),
            "logout_url": reverse("logout"),
            "navigation_sections": build_navigation_sections(user),
            "active_route": "gestao",
            "gestao_active_sub": "",
            "doc_count": docs_qs.count(),
            "form_count": forms_qs.count(),
            "training_count": trainings_qs.count(),
            "gestao_items": gestao_items,
            "create_document_url": reverse("gestao-document-create"),
            "create_form_url": reverse("gestao-form-create"),
            "create_training_url": reverse("gestao-training-create"),
            "list_documents_url": reverse("system-manager-documents"),
            "list_forms_url": reverse("gestao-forms"),
            "list_trainings_url": reverse("gestao-trainings"),
        })
        return context


class SystemManagerDocumentsContextMixin(SystemManagerDocumentsAccessMixin):
    template_name = "app/pages/documents_tree.html"
    active_route = "gestao"
    documents_title = "Gestao de documentos"
    documents_subtitle = (
        "Consulte os documentos por status e pasta e mantenha o "
        "cadastro centralizado na aplicacao."
    )
    documents_badge_primary = "Gestao"
    documents_badge_secondary = "Listagem interna"
    documents_summary_label = "Pastas e documentos internos"

    def _get_selected_status(self):
        return self.request.GET.get("status", "")

    def _get_selected_folder(self):
        return self.request.GET.get("folder", "")

    def _get_selected_folder_id(self):
        raw = self._get_selected_folder()
        try:
            return int(raw) if raw else None
        except (TypeError, ValueError):
            return None

    def _get_selected_sector(self):
        return self.request.GET.get("sector", "")

    def _get_selected_sector_id(self):
        raw = self._get_selected_sector()
        try:
            return int(raw) if raw else None
        except (TypeError, ValueError):
            return None

    def get_system_manager_document_tree(self):
        return build_system_manager_document_tree_nodes(
            status=self._get_selected_status(),
            folder_id=self._get_selected_folder_id(),
            sector_id=self._get_selected_sector_id(),
            user=self.request.user,
        )

    def get_system_manager_documents(self):
        return serialize_system_manager_documents(
            status=self._get_selected_status(),
            folder_id=self._get_selected_folder_id(),
            sector_id=self._get_selected_sector_id(),
            user=self.request.user,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        document_tree = self.get_system_manager_document_tree()
        selected_tree_key = document_tree[0]["key"] if document_tree else ""
        filter_options = list_system_manager_document_filter_options(user=self.request.user)
        context.update(
            {
                "page_title": "Gestao | DocControl",
                "topbar_eyebrow": "Area autenticada",
                "topbar_title": "Gestao",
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
                "active_route": self.active_route,
                "documents_eyebrow": "Gestao",
                "documents_title": self.documents_title,
                "documents_subtitle": self.documents_subtitle,
                "documents_badge_primary": self.documents_badge_primary,
                "documents_badge_secondary": self.documents_badge_secondary,
                "documents_summary_label": self.documents_summary_label,
                "document_tree": document_tree,
                "selected_tree_key": selected_tree_key,
                "system_manager_documents": self.get_system_manager_documents(),
                "system_manager_document_tree": document_tree,
                "system_manager_filter_status_options": filter_options["status_options"],
                "system_manager_filter_sector_options": filter_options["sector_options"],
                "system_manager_filter_folder_options": filter_options["folder_options"],
                "system_manager_selected_status": self._get_selected_status(),
                "system_manager_selected_sector": self._get_selected_sector(),
                "system_manager_selected_folder": self._get_selected_folder(),
                "system_manager_list_url": reverse("system-manager-documents"),
                "system_manager_create_url": reverse("gestao-document-create"),
                "system_manager_attachment_upload_url": reverse(
                    "system-manager-document-attachment-upload"
                ),
                "system_manager_link_options_url": reverse(
                    "system-manager-document-link-options"
                ),
                "system_manager_document_create_submit_label": "Criar documento",
                "gestao_active_sub": "documents",
                "user_can_publish": self.request.user.role in {"analista", "administrador"},
                "workflow_urls": {
                    "request_publication": "document-request-publication",
                    "approve_publication": "document-approve-publication",
                    "request_unpublish": "document-request-unpublish",
                    "approve_unpublish": "document-approve-unpublish",
                },
            }
        )
        return context


class SystemManagerDocumentsListView(SystemManagerDocumentsContextMixin, TemplateView):
    pass


class SystemManagerDocumentAttachmentUploadView(SystemManagerDocumentsAccessMixin, View):
    def post(self, request, *args, **kwargs):
        uploaded_file = request.FILES.get("attachment")
        try:
            result = store_editor_attachment(
                uploaded_file=uploaded_file,
                uploaded_by=request.user,
            )
        except PermissionDenied as exc:
            return JsonResponse({"error": str(exc)}, status=403)
        except ValidationError as exc:
            return JsonResponse({"error": str(exc)}, status=400)
        return JsonResponse(result)


class SystemManagerDocumentLinkOptionsView(SystemManagerDocumentsAccessMixin, View):
    def get(self, request, *args, **kwargs):
        return JsonResponse(
            {
                "results": [
                    {
                        **item,
                        "url": reverse("system-manager-document-detail", args=[item["id"]]),
                    }
                    for item in serialize_system_manager_linkable_documents()
                ]
            }
        )


class SystemManagerDocumentDetailView(SystemManagerDocumentsContextMixin, TemplateView):
    template_name = "app/pages/documents_tree.html"
    documents_title = "Leitura de documento interno"
    documents_subtitle = "Consulte o conteudo do documento mantendo o contexto autenticado."
    documents_badge_primary = "Leitura interna"
    documents_badge_secondary = "Documento"
    documents_summary_label = "Documento interno"

    def get_document(self):
        return get_object_or_404(
            Document.objects.select_related(
                "folder",
                "created_by",
                "updated_by",
                "last_published_version",
            ),
            pk=self.kwargs["document_id"],
            status=DocumentStatus.PUBLISHED,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        document = self.get_document()
        context.update(
            {
                "system_manager_document_reader": {
                    "id": document.pk,
                    "title": document.title,
                    "status": document.get_status_display(),
                    "version_label": document.current_version_label,
                    "folder_path": document.folder.get_full_path() if document.folder_id else "Sem pasta",
                    "updated_at": document.updated_at,
                    "created_by_name": document.created_by.display_name,
                    "content_html": document.current_content,
                }
            }
        )
        return context


class SystemManagerDocumentCreateView(SystemManagerDocumentsContextMixin, FormView):
    form_class = SystemManagerDocumentForm
    success_url = reverse_lazy("system-manager-documents")
    documents_title = "Criacao de documento interno"
    documents_subtitle = (
        "Cadastre um novo documento interno reaproveitando as regras do dominio e "
        "mantendo o fluxo inicial em rascunho."
    )
    documents_badge_primary = "Cadastro interno"
    documents_badge_secondary = "Rascunho inicial"
    documents_summary_label = "Contexto administrativo do modulo de documentos"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        kwargs.setdefault("initial", {})
        selected_folder = self._get_selected_folder()
        if selected_folder and "folder" not in kwargs["initial"]:
            kwargs["initial"]["folder"] = selected_folder
        return kwargs

    def form_valid(self, form):
        create_document(
            title=form.cleaned_data["title"],
            sector=form.cleaned_data.get("sector"),
            folder=form.cleaned_data.get("folder"),
            content=form.cleaned_data.get("content", ""),
            access_groups=form.cleaned_data.get("access_groups"),
            require_acceptance=form.cleaned_data.get("require_acceptance", False),
            linked_form=form.cleaned_data.get("linked_form"),
            created_by=self.request.user,
        )
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["system_manager_document_create_form"] = kwargs.get("form") or self.get_form()
        return context


# ─── LEITOR PÚBLICO DE DOCUMENTOS ─────────────────────────────────────────────

class DocumentPublicReaderView(LoginRequiredMixin, TemplateView):
    """
    Leitor público de documento — acessível a todos os usuários autenticados
    que têm permissão de visualização (via grupos de acesso).
    Exibe o botão de aceite se o documento exige e o usuário ainda não aceitou.
    """
    template_name = "app/pages/document_public_reader.html"

    def get_document(self):
        from django.shortcuts import get_object_or_404
        return get_object_or_404(
            Document.objects.select_related(
                "sector", "folder", "created_by", "last_published_version"
            ),
            slug=self.kwargs["slug"],
            status=DocumentStatus.PUBLISHED,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        document = self.get_document()
        has_accepted = user_has_accepted_current_version(document, user)
        acceptance = get_acceptance_record(document, user)
        context.update(
            _base_context(user,
                active_route="documents",
                page_title=f"{document.title} | DocControl",
                topbar_title="Documentos",
            )
        )
        # URL do formulário vinculado (com parâmetro para redirecionar de volta)
        linked_form_url = None
        user_has_responded_form = False
        if document.linked_form_id:
            linked_form_url = (
                reverse("form-detail", args=[document.linked_form.slug])
                + f"?from_document={document.slug}"
            )
            from apps.forms.selectors import user_has_responded
            user_has_responded_form = user_has_responded(document.linked_form, user)

        from datetime import date
        is_expired = document.expires_at and document.expires_at < date.today()
        context.update({
            "document": document,
            "has_accepted": has_accepted,
            "acceptance": acceptance,
            "accept_url": reverse("document-accept", args=[document.slug]),
            "back_url": reverse("documents-tree"),
            "content_html": document.last_published_version.content_snapshot if document.last_published_version else document.current_content,
            "linked_form": document.linked_form if document.linked_form_id else None,
            "linked_form_url": linked_form_url,
            "user_has_responded_form": user_has_responded_form,
            "is_expired": is_expired,
        })
        return context


def _base_context(user, *, active_route, page_title, topbar_title):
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
        "app_footer_note": "DocControl — plataforma interna de documentos",
        "current_user_name": user.display_name,
        "current_user_role": user.get_role_display(),
        "user_avatar_letter": user.display_name[:1].upper(),
        "logout_url": reverse("logout"),
        "navigation_sections": build_navigation_sections(user),
        "active_route": active_route,
    }


class DocumentAcceptView(LoginRequiredMixin, TemplateView):
    """Endpoint POST que registra o aceite do usuário para o documento."""

    def post(self, request, *args, **kwargs):
        from django.shortcuts import get_object_or_404
        document = get_object_or_404(
            Document, slug=kwargs["slug"], status=DocumentStatus.PUBLISHED
        )
        try:
            accept_document(document=document, user=request.user)
        except ValidationError:
            pass
        return redirect(reverse("document-public-reader", args=[document.slug]))


# ─── WORKFLOW — ações de status via interface web ─────────────────────────────

class _WorkflowActionView(SystemManagerDocumentsAccessMixin, View):
    """Base para todas as ações de workflow. Executa o service e redireciona."""

    def _get_doc(self):
        return get_object_or_404(Document, pk=self.kwargs["document_id"])

    def _execute(self, document):
        raise NotImplementedError

    def post(self, request, *args, **kwargs):
        from django.contrib import messages as msg
        document = self._get_doc()
        try:
            self._execute(document)
            msg.success(request, self._success_msg(document))
        except (PermissionDenied, ValidationError) as exc:
            msg.error(request, str(exc))
        return redirect(reverse("system-manager-documents"))

    def _success_msg(self, document):
        return f'Acao realizada com sucesso em "{document.title}".'


class DocumentRequestPublicationView(_WorkflowActionView):
    def _execute(self, document):
        request_publication(document=document, requested_by=self.request.user)

    def _success_msg(self, document):
        return f'"{document.title}" enviado para aprovacao.'


class DocumentApprovePublicationView(_WorkflowActionView):
    def _execute(self, document):
        approve_publication(document=document, decided_by=self.request.user)

    def _success_msg(self, document):
        return f'"{document.title}" publicado com sucesso.'


class DocumentRequestUnpublishView(_WorkflowActionView):
    def _execute(self, document):
        request_unpublish(document=document, requested_by=self.request.user)

    def _success_msg(self, document):
        return f'"{document.title}" enviado para retirada de publicacao.'


class DocumentApproveUnpublishView(_WorkflowActionView):
    def _execute(self, document):
        approve_unpublish(document=document, decided_by=self.request.user)

    def _success_msg(self, document):
        return f'"{document.title}" retornou para rascunho.'
