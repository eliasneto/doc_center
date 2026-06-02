from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from pathlib import Path
import tempfile

from apps.accounts.models import UserRole
from apps.documents.forms import DocumentAdminForm, SystemManagerDocumentForm
from apps.documents.models import Document, DocumentPendingAction, DocumentStatus
from apps.documents.selectors import (
    build_system_manager_document_tree_nodes,
    list_published_documents_tree,
    list_system_manager_documents,
    serialize_system_manager_documents,
)
from apps.documents.services import (
    approve_publication,
    approve_unpublish,
    create_document,
    request_publication,
    request_unpublish,
    update_document_draft,
)
from apps.taxonomy.models import DocumentSubcategory, DocumentType
from apps.taxonomy.services import ensure_default_taxonomy

User = get_user_model()


class DocumentWorkflowServiceTests(TestCase):
    def setUp(self):
        self.operator = User.objects.create_user(
            username="operador",
            password="secret123",
            email="operador@example.com",
            role=UserRole.OPERATOR,
        )
        self.analyst = User.objects.create_user(
            username="analista",
            password="secret123",
            email="analista@example.com",
            role=UserRole.ANALYST,
        )
        self.document_type = DocumentType.objects.get(code="processos")
        self.subcategory = DocumentSubcategory.objects.get(
            document_type=self.document_type,
            name="Processos Operacionais",
        )

    def test_create_and_publish_document_generates_initial_version(self):
        document = create_document(
            title="Politica de Atendimento",
            document_type=self.document_type,
            subcategory=self.subcategory,
            content="Conteudo inicial",
            created_by=self.operator,
        )

        request_publication(document=document, requested_by=self.operator)
        approve_publication(document=document, decided_by=self.analyst, change_summary="Publicacao inicial")

        document.refresh_from_db()
        self.assertEqual(document.status, DocumentStatus.PUBLISHED)
        self.assertEqual(document.pending_action, DocumentPendingAction.NONE)
        self.assertEqual(document.current_version_label, "1.0")
        self.assertEqual(document.versions.count(), 1)
        self.assertEqual(document.workflow_events.count(), 3)

    def test_published_document_can_request_and_approve_unpublish(self):
        document = create_document(
            title="Fluxo Comercial",
            document_type=self.document_type,
            subcategory=self.subcategory,
            content="Conteudo",
            created_by=self.operator,
        )
        request_publication(document=document, requested_by=self.operator)
        approve_publication(document=document, decided_by=self.analyst)

        request_unpublish(document=document, requested_by=self.operator)
        approve_unpublish(document=document, decided_by=self.analyst)

        document.refresh_from_db()
        self.assertEqual(document.status, DocumentStatus.DRAFT)
        self.assertEqual(document.pending_action, DocumentPendingAction.NONE)
        self.assertIsNone(document.published_at)

    def test_update_draft_rejects_subcategory_from_another_type(self):
        wrong_subcategory = DocumentSubcategory.objects.get(
            document_type__code="politicas",
            name="Politicas Institucionais",
        )
        document = create_document(
            title="Documento",
            document_type=self.document_type,
            subcategory=self.subcategory,
            content="Conteudo",
            created_by=self.operator,
        )

        with self.assertRaises(ValidationError):
            update_document_draft(
                document=document,
                updated_by=self.operator,
                title="Documento atualizado",
                document_type=self.document_type,
                subcategory=wrong_subcategory,
                content="Novo conteudo",
            )

    def test_create_document_sanitizes_rich_html_payload(self):
        document = create_document(
            title="Documento seguro",
            document_type=self.document_type,
            subcategory=self.subcategory,
            content=(
                '<p onclick="hack()">Introducao</p>'
                '<script>alert(1)</script>'
                '<a href="javascript:alert(2)">Link inseguro</a>'
                '<a href="https://doccontrol.example.com" target="_blank">Link seguro</a>'
                '<div class="dc-doc-callout dc-doc-callout--success" data-test="x">Bloco</div>'
            ),
            created_by=self.operator,
        )

        self.assertIn("<p>Introducao</p>", document.current_content)
        self.assertNotIn("onclick", document.current_content)
        self.assertNotIn("<script", document.current_content)
        self.assertNotIn("javascript:alert", document.current_content)
        self.assertIn('target="_blank"', document.current_content)
        self.assertIn('rel="noopener noreferrer"', document.current_content)
        self.assertIn('class="dc-doc-callout dc-doc-callout--success"', document.current_content)

    def test_update_document_draft_sanitizes_html_payload(self):
        document = create_document(
            title="Documento",
            document_type=self.document_type,
            subcategory=self.subcategory,
            content="<p>Base</p>",
            created_by=self.operator,
        )

        update_document_draft(
            document=document,
            updated_by=self.operator,
            title="Documento atualizado",
            document_type=self.document_type,
            subcategory=self.subcategory,
            content='<img src="javascript:alert(1)" onerror="hack()"><p style="color: red; text-align: center;">Texto</p>',
        )

        document.refresh_from_db()
        self.assertNotIn("javascript:alert", document.current_content)
        self.assertNotIn("onerror", document.current_content)
        self.assertIn('style="text-align: center;"', document.current_content)
        self.assertNotIn("color: red", document.current_content)


class TaxonomySeedTests(TestCase):
    def test_ensure_default_taxonomy_populates_official_structure(self):
        result = ensure_default_taxonomy()

        self.assertEqual(result["types"], 7)
        self.assertGreaterEqual(result["subcategories"], 33)
        self.assertTrue(DocumentType.objects.filter(code="processos").exists())
        self.assertTrue(
            DocumentSubcategory.objects.filter(
                document_type__code="processos",
                name="Processos Operacionais",
            ).exists()
        )


class PublishedTreeSelectorTests(TestCase):
    def setUp(self):
        self.operator = User.objects.create_user(
            username="operador-tree",
            password="secret123",
            email="operador-tree@example.com",
            role=UserRole.OPERATOR,
        )
        self.analyst = User.objects.create_user(
            username="analista-tree",
            password="secret123",
            email="analista-tree@example.com",
            role=UserRole.ANALYST,
        )
        self.document_type = DocumentType.objects.get(code="processos")
        self.subcategory = DocumentSubcategory.objects.get(
            document_type=self.document_type,
            name="Processos Operacionais",
        )

    def test_selector_returns_only_published_documents(self):
        published_document = create_document(
            title="Documento Publicado",
            document_type=self.document_type,
            subcategory=self.subcategory,
            content="Publicado",
            created_by=self.operator,
        )
        request_publication(document=published_document, requested_by=self.operator)
        approve_publication(document=published_document, decided_by=self.analyst)

        draft_document = create_document(
            title="Documento Rascunho",
            document_type=self.document_type,
            subcategory=self.subcategory,
            content="Rascunho",
            created_by=self.operator,
        )
        request_publication(document=draft_document, requested_by=self.operator)

        tree = list_published_documents_tree()
        selected_type = next(item for item in tree if item.code == "processos")
        type_document_titles = [document.title for document in selected_type.documents.all()]
        subcategory_titles = [
            document.title
            for subcategory in selected_type.subcategories.all()
            if subcategory.name == "Processos Operacionais"
            for document in subcategory.documents.all()
        ]

        self.assertIn("Documento Publicado", type_document_titles)
        self.assertNotIn("Documento Rascunho", type_document_titles)
        self.assertIn("Documento Publicado", subcategory_titles)
        self.assertNotIn("Documento Rascunho", subcategory_titles)


class SystemManagerSelectorTests(TestCase):
    def setUp(self):
        self.operator = User.objects.create_user(
            username="operador-system-manager",
            password="secret123",
            email="operador-system-manager@example.com",
            role=UserRole.OPERATOR,
        )
        self.analyst = User.objects.create_user(
            username="analista-system-manager",
            password="secret123",
            email="analista-system-manager@example.com",
            role=UserRole.ANALYST,
        )
        self.process_type = DocumentType.objects.get(code="processos")
        self.process_subcategory = DocumentSubcategory.objects.get(
            document_type=self.process_type,
            name="Processos Operacionais",
        )
        self.policy_type = DocumentType.objects.get(code="politicas")
        self.policy_subcategory = DocumentSubcategory.objects.get(
            document_type=self.policy_type,
            name="Politicas Institucionais",
        )

    def test_selector_filters_documents_by_status_and_type(self):
        draft_document = create_document(
            title="Documento Operacional",
            document_type=self.process_type,
            subcategory=self.process_subcategory,
            content="Rascunho interno",
            created_by=self.operator,
        )
        published_document = create_document(
            title="Politica Publicada",
            document_type=self.policy_type,
            subcategory=self.policy_subcategory,
            content="Conteudo publicado",
            created_by=self.operator,
        )
        request_publication(document=published_document, requested_by=self.operator)
        approve_publication(document=published_document, decided_by=self.analyst)

        filtered_documents = list(
            list_system_manager_documents(
                status=DocumentStatus.DRAFT,
                document_type_id=self.process_type.pk,
            )
        )

        self.assertEqual([document.pk for document in filtered_documents], [draft_document.pk])
        self.assertNotIn(published_document.pk, [document.pk for document in filtered_documents])

    def test_serialized_documents_include_creation_and_update_timestamps(self):
        document = create_document(
            title="Documento com datas",
            document_type=self.process_type,
            subcategory=self.process_subcategory,
            content="Conteudo com auditoria",
            created_by=self.operator,
        )

        serialized_documents = serialize_system_manager_documents()

        selected_document = next(item for item in serialized_documents if item["id"] == document.pk)
        self.assertIsNotNone(selected_document["created_at"])
        self.assertIsNotNone(selected_document["updated_at"])

    def test_tree_builder_groups_internal_documents_by_type_and_subcategory(self):
        create_document(
            title="Fluxo Interno",
            document_type=self.process_type,
            subcategory=self.process_subcategory,
            content="Conteudo operacional",
            created_by=self.operator,
        )

        tree = build_system_manager_document_tree_nodes()

        self.assertEqual(tree[0]["kind"], "tipo")
        self.assertEqual(tree[0]["title"], self.process_type.name)
        self.assertEqual(tree[0]["children"][0]["kind"], "subcategoria")
        self.assertEqual(tree[0]["children"][0]["title"], self.process_subcategory.name)
        self.assertEqual(tree[0]["children"][0]["children"][0]["title"], "Fluxo Interno")


class DocumentAdminIntegrationTests(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_user(
            username="qa-admin",
            password="Admin@123456",
            email="qa-admin@example.com",
            role=UserRole.ADMINISTRATOR,
        )
        self.client = Client()
        self.client.force_login(self.admin_user)
        self.document_type = DocumentType.objects.get(code="processos")
        self.subcategory = DocumentSubcategory.objects.get(
            document_type=self.document_type,
            name="Processos Operacionais",
        )

    def test_admin_add_document_creates_draft_without_status_input(self):
        response = self.client.post(
            reverse("admin:documents_document_add"),
            {
                "title": "Manual Operacional",
                "document_type": self.document_type.pk,
                "subcategory": self.subcategory.pk,
                "current_content": "Conteudo inicial",
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        document = Document.objects.get(title="Manual Operacional")
        self.assertEqual(document.status, DocumentStatus.DRAFT)
        self.assertEqual(document.pending_action, DocumentPendingAction.NONE)
        self.assertEqual(document.created_by, self.admin_user)
        self.assertEqual(document.updated_by, self.admin_user)
        self.assertEqual(document.workflow_events.count(), 1)

    def test_admin_actions_request_and_approve_publication(self):
        document = create_document(
            title="Politica do Admin",
            document_type=self.document_type,
            subcategory=self.subcategory,
            content="Conteudo do admin",
            created_by=self.admin_user,
        )

        changelist_url = reverse("admin:documents_document_changelist")
        request_response = self.client.post(
            changelist_url,
            {
                "action": "action_request_publication",
                "_selected_action": [str(document.pk)],
                "index": 0,
            },
            follow=True,
        )
        self.assertEqual(request_response.status_code, 200)

        document.refresh_from_db()
        self.assertEqual(document.status, DocumentStatus.WAITING_APPROVAL)
        self.assertEqual(document.pending_action, DocumentPendingAction.PUBLICATION)

        approve_response = self.client.post(
            changelist_url,
            {
                "action": "action_approve_publication",
                "_selected_action": [str(document.pk)],
                "index": 0,
            },
            follow=True,
        )
        self.assertEqual(approve_response.status_code, 200)

        document.refresh_from_db()
        self.assertEqual(document.status, DocumentStatus.PUBLISHED)
        self.assertEqual(document.current_version_label, "1.0")
        self.assertEqual(document.versions.count(), 1)

    def test_non_administrator_cannot_access_document_admin(self):
        operator = User.objects.create_user(
            username="qa-operator",
            password="secret123",
            email="qa-operator@example.com",
            role=UserRole.OPERATOR,
        )

        self.client.force_login(operator)
        response = self.client.get(reverse("admin:documents_document_changelist"))

        self.assertIn(response.status_code, (302, 403))

    def test_document_admin_form_limits_subcategories_to_selected_type(self):
        form = DocumentAdminForm(
            data={
                "title": "Documento filtrado",
                "document_type": self.document_type.pk,
                "current_content": "Conteudo",
            }
        )

        subcategory_ids = list(form.fields["subcategory"].queryset.values_list("id", flat=True))

        self.assertIn(self.subcategory.pk, subcategory_ids)
        self.assertNotIn(
            DocumentSubcategory.objects.get(
                document_type__code="manuais-e-sistemas",
                name="Guias de Acesso",
            ).pk,
            subcategory_ids,
        )

    def test_document_admin_form_starts_with_disabled_subcategory_without_type(self):
        form = DocumentAdminForm()

        self.assertEqual(form.fields["subcategory"].queryset.count(), 0)
        self.assertEqual(form.fields["subcategory"].widget.attrs.get("disabled"), "disabled")
        self.assertEqual(
            form.fields["subcategory"].help_text,
            "Selecione um tipo principal para carregar as subcategorias.",
        )

    def test_subcategory_options_endpoint_returns_only_selected_type(self):
        response = self.client.get(
            reverse("admin:documents_document_subcategory_options"),
            {"document_type_id": self.document_type.pk},
        )

        self.assertEqual(response.status_code, 200)
        result_ids = {item["id"] for item in response.json()["results"]}

        self.assertIn(self.subcategory.pk, result_ids)
        self.assertNotIn(
            DocumentSubcategory.objects.get(
                document_type__code="manuais-e-sistemas",
                name="Guias de Acesso",
            ).pk,
            result_ids,
        )

    def test_subcategory_options_endpoint_returns_empty_without_selected_type(self):
        response = self.client.get(reverse("admin:documents_document_subcategory_options"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["results"], [])


class SystemManagerDocumentViewTests(TestCase):
    def setUp(self):
        self.user_final = User.objects.create_user(
            username="usuario-final-interno",
            password="secret123",
            email="usuario-final-interno@example.com",
            role=UserRole.USER_FINAL,
        )
        self.operator = User.objects.create_user(
            username="operador-interno",
            password="secret123",
            email="operador-interno@example.com",
            role=UserRole.OPERATOR,
        )
        self.analyst = User.objects.create_user(
            username="analista-interno",
            password="secret123",
            email="analista-interno@example.com",
            role=UserRole.ANALYST,
        )
        self.administrator = User.objects.create_user(
            username="administrador-interno",
            password="secret123",
            email="administrador-interno@example.com",
            role=UserRole.ADMINISTRATOR,
        )
        self.process_type = DocumentType.objects.get(code="processos")
        self.process_subcategory = DocumentSubcategory.objects.get(
            document_type=self.process_type,
            name="Processos Operacionais",
        )
        self.policy_type = DocumentType.objects.get(code="politicas")
        self.policy_subcategory = DocumentSubcategory.objects.get(
            document_type=self.policy_type,
            name="Politicas Institucionais",
        )
        self.client = Client()

    def test_user_final_cannot_access_internal_documents_routes(self):
        self.client.force_login(self.user_final)

        list_response = self.client.get(reverse("system-manager-documents"))
        create_response = self.client.get(reverse("system-manager-document-create"))
        subcategory_response = self.client.get(
            reverse("system-manager-document-subcategory-options"),
            {"document_type_id": self.process_type.pk},
        )

        self.assertEqual(list_response.status_code, 403)
        self.assertEqual(create_response.status_code, 403)
        self.assertEqual(subcategory_response.status_code, 403)

    def test_internal_roles_can_access_list_and_create_routes(self):
        for user in (self.operator, self.analyst, self.administrator):
            with self.subTest(role=user.role):
                self.client.force_login(user)
                list_response = self.client.get(reverse("system-manager-documents"))
                create_response = self.client.get(reverse("system-manager-document-create"))
                subcategory_response = self.client.get(
                    reverse("system-manager-document-subcategory-options"),
                    {"document_type_id": self.process_type.pk},
                )
                self.assertEqual(list_response.status_code, 200)
                self.assertEqual(create_response.status_code, 200)
                self.assertEqual(subcategory_response.status_code, 200)

    def test_internal_subcategory_options_route_returns_only_selected_type(self):
        self.client.force_login(self.operator)

        response = self.client.get(
            reverse("system-manager-document-subcategory-options"),
            {"document_type_id": self.process_type.pk},
        )

        self.assertEqual(response.status_code, 200)
        result_ids = {item["id"] for item in response.json()["results"]}
        self.assertIn(self.process_subcategory.pk, result_ids)
        self.assertNotIn(self.policy_subcategory.pk, result_ids)

    def test_internal_link_options_route_returns_only_published_internal_document_targets(self):
        linked_document = create_document(
            title="Documento vinculado",
            document_type=self.process_type,
            subcategory=self.process_subcategory,
            content="<p>Conteudo</p>",
            created_by=self.operator,
        )
        draft_document = create_document(
            title="Documento rascunho nao linkavel",
            document_type=self.process_type,
            subcategory=self.process_subcategory,
            content="<p>Rascunho</p>",
            created_by=self.operator,
        )
        request_publication(document=linked_document, requested_by=self.operator)
        approve_publication(document=linked_document, decided_by=self.analyst)
        self.client.force_login(self.operator)

        response = self.client.get(reverse("system-manager-document-link-options"))

        self.assertEqual(response.status_code, 200)
        payload = response.json()["results"]
        selected_item = next(item for item in payload if item["id"] == linked_document.pk)
        self.assertEqual(
            selected_item["url"],
            reverse("system-manager-document-detail", args=[linked_document.pk]),
        )
        self.assertNotIn(draft_document.pk, [item["id"] for item in payload])

    def test_internal_attachment_upload_route_rejects_user_final(self):
        self.client.force_login(self.user_final)

        response = self.client.post(
            reverse("system-manager-document-attachment-upload"),
            {"attachment": SimpleUploadedFile("manual.pdf", b"pdf-content")},
        )

        self.assertEqual(response.status_code, 403)

    def test_user_final_cannot_access_internal_document_detail_or_link_options(self):
        document = create_document(
            title="Documento interno bloqueado",
            document_type=self.process_type,
            subcategory=self.process_subcategory,
            content="<p>Conteudo interno</p>",
            created_by=self.operator,
        )
        self.client.force_login(self.user_final)

        detail_response = self.client.get(
            reverse("system-manager-document-detail", args=[document.pk])
        )
        link_response = self.client.get(reverse("system-manager-document-link-options"))

        self.assertEqual(detail_response.status_code, 403)
        self.assertEqual(link_response.status_code, 403)

    def test_internal_user_can_access_filtered_list_context(self):
        draft_document = create_document(
            title="Fluxo de abertura",
            document_type=self.process_type,
            subcategory=self.process_subcategory,
            content="Conteudo de rascunho",
            created_by=self.operator,
        )
        published_document = create_document(
            title="Politica corporativa",
            document_type=self.policy_type,
            subcategory=self.policy_subcategory,
            content="Conteudo publicado",
            created_by=self.operator,
        )
        request_publication(document=published_document, requested_by=self.operator)
        approve_publication(document=published_document, decided_by=self.analyst)

        self.client.force_login(self.operator)
        response = self.client.get(
            reverse("system-manager-documents"),
            {
                "status": DocumentStatus.DRAFT,
                "document_type": self.process_type.pk,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "app/pages/documents_tree.html")
        self.assertEqual(response.context["active_route"], "system-manager")
        self.assertEqual(response.context["system_manager_selected_status"], DocumentStatus.DRAFT)
        self.assertEqual(response.context["system_manager_selected_document_type"], str(self.process_type.pk))
        self.assertEqual(
            [item["id"] for item in response.context["system_manager_documents"]],
            [draft_document.pk],
        )
        self.assertNotIn(
            published_document.pk,
            [item["id"] for item in response.context["system_manager_documents"]],
        )

    def test_internal_create_route_uses_application_form_and_creates_draft(self):
        self.client.force_login(self.administrator)

        get_response = self.client.get(reverse("system-manager-document-create"))

        self.assertEqual(get_response.status_code, 200)
        self.assertIsInstance(
            get_response.context["system_manager_document_create_form"],
            SystemManagerDocumentForm,
        )

        post_response = self.client.post(
            reverse("system-manager-document-create"),
            {
                "title": "Manual de cadastro",
                "document_type": self.process_type.pk,
                "subcategory": self.process_subcategory.pk,
                "content": "Conteudo inicial do cadastro",
            },
        )

        self.assertRedirects(post_response, reverse("system-manager-documents"))
        document = Document.objects.get(title="Manual de cadastro")
        self.assertEqual(document.status, DocumentStatus.DRAFT)
        self.assertEqual(document.created_by, self.administrator)
        self.assertEqual(document.updated_by, self.administrator)
        self.assertEqual(document.workflow_events.count(), 1)

    def test_internal_create_route_renders_complete_editor_toolbar_contract(self):
        self.client.force_login(self.administrator)

        response = self.client.get(reverse("system-manager-document-create"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-sm-document-form', html=False)
        self.assertContains(response, 'data-subcategory-options-url="', html=False)
        self.assertContains(response, 'data-attachment-upload-url="', html=False)
        self.assertContains(response, 'data-link-options-url="', html=False)
        self.assertContains(response, 'data-sm-editor-mode="visual"', html=False)
        self.assertContains(response, 'data-sm-editor-mode="html"', html=False)
        self.assertContains(response, 'data-sm-editor-block="P"', html=False)
        self.assertContains(response, 'data-sm-editor-block="H2"', html=False)
        self.assertContains(response, 'data-sm-editor-block="H3"', html=False)
        self.assertContains(response, 'data-sm-editor-command="bold"', html=False)
        self.assertContains(response, 'data-sm-editor-command="italic"', html=False)
        self.assertContains(response, 'data-sm-editor-command="underline"', html=False)
        self.assertContains(response, 'data-sm-editor-command="insertUnorderedList"', html=False)
        self.assertContains(response, 'data-sm-editor-command="insertOrderedList"', html=False)
        self.assertContains(response, 'data-sm-editor-command="justifyLeft"', html=False)
        self.assertContains(response, 'data-sm-editor-command="justifyCenter"', html=False)
        self.assertContains(response, 'data-sm-editor-command="justifyRight"', html=False)
        self.assertContains(response, 'data-sm-editor-callout="success"', html=False)
        self.assertContains(response, 'data-sm-editor-callout="warning"', html=False)
        self.assertContains(response, 'data-sm-editor-callout="danger"', html=False)
        self.assertContains(response, 'data-sm-editor-insert="table"', html=False)
        self.assertContains(response, 'data-sm-editor-table-action="add-row"', html=False)
        self.assertContains(response, 'data-sm-editor-table-action="add-column"', html=False)
        self.assertContains(response, 'data-sm-editor-table-action="remove-row"', html=False)
        self.assertContains(response, 'data-sm-editor-table-action="remove-column"', html=False)
        self.assertContains(response, 'data-sm-editor-insert="link"', html=False)
        self.assertContains(response, 'data-sm-editor-insert="image"', html=False)
        self.assertContains(response, 'data-sm-editor-insert="attachment"', html=False)
        self.assertContains(response, 'data-sm-editor-command="undo"', html=False)
        self.assertContains(response, 'data-sm-editor-command="redo"', html=False)
        self.assertContains(response, 'data-sm-link-mode="external"', html=False)
        self.assertContains(response, 'data-sm-link-mode="internal"', html=False)
        self.assertContains(response, 'data-sm-link-submit', html=False)
        self.assertContains(response, 'data-sm-attachment-file', html=False)
        self.assertContains(response, 'data-sm-attachment-submit', html=False)

    def test_internal_create_route_preserves_visual_editor_snippets_when_safe(self):
        self.client.force_login(self.administrator)

        response = self.client.post(
            reverse("system-manager-document-create"),
            {
                "title": "Manual completo",
                "document_type": self.process_type.pk,
                "subcategory": self.process_subcategory.pk,
                "editor_mode": "visual",
                "content": (
                    '<h2>Titulo</h2>'
                    '<div class="dc-doc-callout dc-doc-callout--success"><strong>Sucesso</strong>'
                    '<p>Bloco importante</p></div>'
                    '<table class="dc-doc-table"><tbody><tr><th>Coluna 1</th></tr>'
                    '<tr><td>Conteudo</td></tr></tbody></table>'
                    '<p class="dc-doc-image"><img src="https://example.com/imagem.png" alt="Imagem do documento"></p>'
                ),
            },
        )

        self.assertRedirects(response, reverse("system-manager-documents"))
        document = Document.objects.get(title="Manual completo")
        self.assertIn('class="dc-doc-callout dc-doc-callout--success"', document.current_content)
        self.assertIn('class="dc-doc-table"', document.current_content)
        self.assertIn('class="dc-doc-image"', document.current_content)
        self.assertIn('src="https://example.com/imagem.png"', document.current_content)

    def test_internal_create_route_sanitizes_visual_editor_payload(self):
        self.client.force_login(self.administrator)

        response = self.client.post(
            reverse("system-manager-document-create"),
            {
                "title": "Manual visual",
                "document_type": self.process_type.pk,
                "subcategory": self.process_subcategory.pk,
                "editor_mode": "visual",
                "content": (
                    '<h2 onclick="hack()">Titulo</h2>'
                    '<p style="text-align: right; color: red;">Texto</p>'
                    '<img src="https://example.com/imagem.png" onerror="hack()">'
                ),
            },
        )

        self.assertRedirects(response, reverse("system-manager-documents"))
        document = Document.objects.get(title="Manual visual")
        self.assertIn("<h2>Titulo</h2>", document.current_content)
        self.assertIn('style="text-align: right;"', document.current_content)
        self.assertIn('src="https://example.com/imagem.png"', document.current_content)
        self.assertNotIn("onclick", document.current_content)
        self.assertNotIn("onerror", document.current_content)

    def test_internal_create_route_preserves_attachment_markup_when_safe(self):
        self.client.force_login(self.administrator)

        response = self.client.post(
            reverse("system-manager-document-create"),
            {
                "title": "Manual com anexo",
                "document_type": self.process_type.pk,
                "subcategory": self.process_subcategory.pk,
                "editor_mode": "visual",
                "content": (
                    '<p class="dc-doc-attachment">'
                    '<a href="https://example.com/anexo.pdf" target="_blank">Anexo: Manual PDF</a>'
                    "</p>"
                ),
            },
        )

        self.assertRedirects(response, reverse("system-manager-documents"))
        document = Document.objects.get(title="Manual com anexo")
        self.assertIn('class="dc-doc-attachment"', document.current_content)
        self.assertIn('href="https://example.com/anexo.pdf"', document.current_content)
        self.assertIn('rel="noopener noreferrer"', document.current_content)

    def test_internal_attachment_upload_route_returns_media_url(self):
        self.client.force_login(self.administrator)

        with tempfile.TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                response = self.client.post(
                    reverse("system-manager-document-attachment-upload"),
                    {"attachment": SimpleUploadedFile("manual.pdf", b"pdf-content")},
                )

                self.assertEqual(response.status_code, 200)
                payload = response.json()
                self.assertEqual(payload["name"], "manual.pdf")
                self.assertTrue(payload["url"].startswith("/media/document-attachments/"))
                saved_files = list(Path(media_root).rglob("*.pdf"))
                self.assertEqual(len(saved_files), 1)

    def test_internal_document_detail_renders_current_content(self):
        document = create_document(
            title="Documento navegavel",
            document_type=self.process_type,
            subcategory=self.process_subcategory,
            content='<p>Leia <a href="https://example.com">aqui</a></p>',
            created_by=self.administrator,
        )
        request_publication(document=document, requested_by=self.administrator)
        approve_publication(document=document, decided_by=self.administrator)
        self.client.force_login(self.operator)

        response = self.client.get(reverse("system-manager-document-detail", args=[document.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Documento navegavel")
        self.assertContains(response, "Leia")
        self.assertContains(response, 'href="https://example.com"', html=False)

    def test_internal_document_detail_rejects_unpublished_document(self):
        document = create_document(
            title="Documento interno nao publicado",
            document_type=self.process_type,
            subcategory=self.process_subcategory,
            content="<p>Conteudo interno</p>",
            created_by=self.administrator,
        )
        self.client.force_login(self.operator)

        response = self.client.get(reverse("system-manager-document-detail", args=[document.pk]))

        self.assertEqual(response.status_code, 404)

    def test_internal_create_route_preserves_internal_link_markup_when_safe(self):
        self.client.force_login(self.administrator)
        target_document = create_document(
            title="Documento de destino",
            document_type=self.process_type,
            subcategory=self.process_subcategory,
            content="<p>Destino</p>",
            created_by=self.administrator,
        )

        response = self.client.post(
            reverse("system-manager-document-create"),
            {
                "title": "Manual com link interno",
                "document_type": self.process_type.pk,
                "subcategory": self.process_subcategory.pk,
                "editor_mode": "visual",
                "content": (
                    '<p><a href="' +
                    reverse("system-manager-document-detail", args=[target_document.pk]) +
                    '">Clique aqui</a></p>'
                ),
            },
        )

        self.assertRedirects(response, reverse("system-manager-documents"))
        document = Document.objects.get(title="Manual com link interno")
        self.assertIn('href="/app/system-manager/documents/', document.current_content)
        self.assertIn(">Clique aqui</a>", document.current_content)
