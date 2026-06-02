from django.contrib import admin, messages
from django.core.exceptions import ValidationError

from apps.core.admin import AdministratorOnlyAdminMixin
from apps.documents.forms import DocumentAdminForm
from apps.documents.models import Document, DocumentVersion, DocumentWorkflowEvent
from apps.documents.services import (
    create_document,
    approve_publication,
    approve_unpublish,
    request_publication,
    request_unpublish,
    update_document_draft,
)


@admin.register(Document)
class DocumentAdmin(AdministratorOnlyAdminMixin):
    form = DocumentAdminForm
    add_fieldsets = (
        (
            None,
            {
                "fields": (
                    "title",
                    "document_code",
                    "description",
                    "sector",
                    "folder",
                    "owner",
                    "tags",
                    "expires_at",
                    "review_at",
                    "require_acceptance",
                    "linked_form",
                    "access_groups",
                    "current_content",
                )
            },
        ),
    )
    list_display = (
        "title",
        "sector",
        "folder",
        "status",
        "pending_action",
        "current_version_display",
        "created_by",
        "updated_by",
        "published_at",
    )
    list_filter = ("status", "pending_action", "sector", "folder")
    search_fields = ("title", "slug", "current_content")
    readonly_fields = (
        "slug",
        "current_version_display",
        "created_by",
        "updated_by",
        "published_at",
        "publication_requested_at",
        "created_at",
        "updated_at",
    )
    actions = (
        "action_request_publication",
        "action_approve_publication",
        "action_request_unpublish",
        "action_approve_unpublish",
    )

    filter_horizontal = ("access_groups",)
    fieldsets = (
        (
            None,
            {
                "fields": (
                    "title",
                    "document_code",
                    "description",
                    "sector",
                    "folder",
                    "owner",
                    "tags",
                    "expires_at",
                    "review_at",
                    "require_acceptance",
                    "linked_form",
                    "access_groups",
                    "current_content",
                )
            },
        ),
        (
            "Controle",
            {
                "fields": (
                    "status",
                    "pending_action",
                    "current_version_display",
                    "slug",
                    "published_at",
                    "publication_requested_at",
                )
            },
        ),
        (
            "Auditoria",
            {
                "fields": (
                    "created_by",
                    "updated_by",
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )

    @admin.display(description="Versao atual")
    def current_version_display(self, obj):
        return obj.current_version_label

    def get_fieldsets(self, request, obj=None):
        if obj is None:
            return self.add_fieldsets
        return super().get_fieldsets(request, obj=obj)

    def get_readonly_fields(self, request, obj=None):
        readonly_fields = list(super().get_readonly_fields(request, obj))
        if obj:
            readonly_fields.append("status")
            readonly_fields.append("pending_action")
        return readonly_fields

    def save_model(self, request, obj, form, change):
        cleaned_data = form.cleaned_data
        if change:
            update_document_draft(
                document=obj,
                updated_by=request.user,
                title=cleaned_data["title"],
                sector=cleaned_data.get("sector"),
                folder=cleaned_data.get("folder"),
                content=cleaned_data.get("current_content", ""),
                access_groups=cleaned_data.get("access_groups"),
            )
            return

        created_document = create_document(
            title=cleaned_data["title"],
            sector=cleaned_data.get("sector"),
            folder=cleaned_data.get("folder"),
            content=cleaned_data.get("current_content", ""),
            access_groups=cleaned_data.get("access_groups"),
            created_by=request.user,
        )
        obj.pk = created_document.pk

    def response_add(self, request, obj, post_url_continue=None):
        self.message_user(request, f'O documento "{obj.title}" foi criado como rascunho.', level=messages.SUCCESS)
        return super().response_add(request, obj, post_url_continue)

    def _run_action(self, request, queryset, service, success_message):
        success_count = 0
        for document in queryset:
            try:
                service(document=document, requested_by=request.user)
                success_count += 1
            except TypeError:
                try:
                    service(document=document, decided_by=request.user)
                    success_count += 1
                except ValidationError as exc:
                    self.message_user(request, f"{document}: {exc}", level=messages.ERROR)
            except ValidationError as exc:
                self.message_user(request, f"{document}: {exc}", level=messages.ERROR)
        if success_count:
            self.message_user(request, success_message.format(count=success_count), level=messages.SUCCESS)

    @admin.action(description="Solicitar publicacao dos documentos selecionados")
    def action_request_publication(self, request, queryset):
        self._run_action(
            request,
            queryset,
            request_publication,
            "{count} documento(s) enviados para aprovacao.",
        )

    @admin.action(description="Aprovar publicacao dos documentos selecionados")
    def action_approve_publication(self, request, queryset):
        success_count = 0
        for document in queryset:
            try:
                approve_publication(document=document, decided_by=request.user)
                success_count += 1
            except ValidationError as exc:
                self.message_user(request, f"{document}: {exc}", level=messages.ERROR)
        if success_count:
            self.message_user(
                request,
                f"{success_count} documento(s) publicados com incremento de versao padrao.",
                level=messages.SUCCESS,
            )

    @admin.action(description="Solicitar retirada de publicacao dos documentos selecionados")
    def action_request_unpublish(self, request, queryset):
        self._run_action(
            request,
            queryset,
            request_unpublish,
            "{count} documento(s) enviados para retirada de publicacao.",
        )

    @admin.action(description="Aprovar retirada de publicacao dos documentos selecionados")
    def action_approve_unpublish(self, request, queryset):
        success_count = 0
        for document in queryset:
            try:
                approve_unpublish(document=document, decided_by=request.user)
                success_count += 1
            except ValidationError as exc:
                self.message_user(request, f"{document}: {exc}", level=messages.ERROR)
        if success_count:
            self.message_user(
                request,
                f"{success_count} documento(s) retornaram para rascunho.",
                level=messages.SUCCESS,
            )


@admin.register(DocumentVersion)
class DocumentVersionAdmin(AdministratorOnlyAdminMixin):
    list_display = ("document", "version_label", "is_major_change", "published_by", "published_at")
    list_filter = ("is_major_change", "published_at")
    search_fields = ("document__title", "change_summary")
    readonly_fields = (
        "document",
        "version_major",
        "version_minor",
        "version_label_display",
        "content_snapshot",
        "change_summary",
        "is_major_change",
        "published_by",
        "published_at",
        "created_at",
        "updated_at",
    )

    @admin.display(description="Versao")
    def version_label_display(self, obj):
        return obj.version_label

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return self.has_view_permission(request, obj=obj)

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(DocumentWorkflowEvent)
class DocumentWorkflowEventAdmin(AdministratorOnlyAdminMixin):
    list_display = ("document", "action", "from_status", "to_status", "requested_by", "decided_by", "created_at")
    list_filter = ("action", "to_status", "created_at")
    search_fields = ("document__title", "note", "requested_by__username", "decided_by__username")
    readonly_fields = (
        "document",
        "action",
        "from_status",
        "to_status",
        "requested_by",
        "decided_by",
        "note",
        "created_at",
        "updated_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return self.has_view_permission(request, obj=obj)

    def has_delete_permission(self, request, obj=None):
        return False
