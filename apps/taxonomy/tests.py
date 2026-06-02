from django.apps import apps
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from apps.accounts.models import UserRole
from apps.documents.services import create_document
from apps.taxonomy.models import DocumentSubcategory, DocumentType
from apps.taxonomy.services import ensure_default_taxonomy, validate_subcategory_for_type

User = get_user_model()


class TaxonomyServiceTests(TestCase):
    def test_validate_subcategory_for_type_rejects_inconsistent_pair(self):
        first_type = DocumentType.objects.get(code="processos")
        second_type = DocumentType.objects.get(code="politicas")
        subcategory = DocumentSubcategory.objects.get(
            document_type=second_type,
            name="Politicas Institucionais",
        )

        with self.assertRaises(ValidationError):
            validate_subcategory_for_type(first_type, subcategory)

    def test_ensure_default_taxonomy_is_idempotent(self):
        result = ensure_default_taxonomy()

        self.assertEqual(result["types"], 7)
        self.assertEqual(DocumentType.objects.count(), 7)

    def test_ensure_default_taxonomy_does_not_overwrite_existing_type_name(self):
        document_type = DocumentType.objects.get(code="processos")
        document_type.name = "Processos Customizados"
        document_type.save(update_fields=["name"])

        ensure_default_taxonomy()

        document_type.refresh_from_db()
        self.assertEqual(document_type.name, "Processos Customizados")

    def test_ensure_default_taxonomy_does_not_reactivate_existing_subcategory(self):
        subcategory = DocumentSubcategory.objects.get(
            document_type__code="processos",
            name="Processos Operacionais",
        )
        subcategory.is_active = False
        subcategory.save(update_fields=["is_active"])

        ensure_default_taxonomy()

        subcategory.refresh_from_db()
        self.assertFalse(subcategory.is_active)


class DocumentTypeAdminTests(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_user(
            username="taxonomy-admin",
            password="Admin@123456",
            email="taxonomy-admin@example.com",
            role=UserRole.ADMINISTRATOR,
        )
        self.client = Client()
        self.client.force_login(self.admin_user)

    def test_app_uses_business_friendly_verbose_name(self):
        self.assertEqual(apps.get_app_config("taxonomy").verbose_name, "Classificacao de documentos")

    def test_admin_index_shows_business_friendly_group_name(self):
        response = self.client.get(reverse("admin:index"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Classificacao de documentos")
        self.assertNotContains(response, "Taxonomy")

    def test_admin_can_create_document_type(self):
        response = self.client.post(
            reverse("admin:taxonomy_documenttype_add"),
            {
                "name": "Normas",
                "code": "normas",
                "description": "Normas internas",
                "sort_order": 99,
                "is_active": "on",
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(DocumentType.objects.filter(code="normas", name="Normas").exists())

    def test_admin_can_update_document_type(self):
        document_type = DocumentType.objects.create(
            code="temporario-edicao",
            name="Temporario Edicao",
            sort_order=41,
            is_active=True,
            is_system=False,
        )

        response = self.client.post(
            reverse("admin:taxonomy_documenttype_change", args=[document_type.pk]),
            {
                "name": "Temporario Revisado",
                "code": "temporario-revisado",
                "description": "Descricao atualizada",
                "sort_order": 42,
                "is_active": "on",
            },
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        document_type.refresh_from_db()
        self.assertEqual(document_type.name, "Temporario Revisado")
        self.assertEqual(document_type.code, "temporario-revisado")
        self.assertEqual(document_type.sort_order, 42)

    def test_admin_can_delete_document_type_without_dependencies(self):
        document_type = DocumentType.objects.create(
            code="temporario",
            name="Temporario",
            sort_order=88,
            is_active=True,
            is_system=False,
        )

        response = self.client.post(
            reverse("admin:taxonomy_documenttype_delete", args=[document_type.pk]),
            {"post": "yes"},
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(DocumentType.objects.filter(pk=document_type.pk).exists())

    def test_admin_blocks_delete_of_document_type_with_dependencies(self):
        document_type = DocumentType.objects.create(
            code="com-dependencia",
            name="Com Dependencia",
            sort_order=77,
            is_active=True,
            is_system=False,
        )
        DocumentSubcategory.objects.create(
            document_type=document_type,
            code="dependencia",
            name="Dependencia",
            sort_order=1,
            is_active=True,
        )

        response = self.client.post(
            reverse("admin:taxonomy_documenttype_delete", args=[document_type.pk]),
            {"post": "yes"},
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(DocumentType.objects.filter(pk=document_type.pk).exists())

    def test_admin_blocks_delete_of_document_type_linked_to_document(self):
        document_type = DocumentType.objects.create(
            code="com-documento",
            name="Com Documento",
            sort_order=76,
            is_active=True,
            is_system=False,
        )
        create_document(
            title="Documento Vinculado",
            document_type=document_type,
            subcategory=None,
            content="Conteudo",
            created_by=self.admin_user,
        )

        response = self.client.post(
            reverse("admin:taxonomy_documenttype_delete", args=[document_type.pk]),
            {"post": "yes"},
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(DocumentType.objects.filter(pk=document_type.pk).exists())
