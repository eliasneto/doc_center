import os
from unittest import mock

from django.contrib.auth import get_user_model
from django.test import Client
from django.test import TestCase
from django.urls import reverse

from apps.accounts.bootstrap import ensure_administrator_user
from apps.accounts.models import UserRole
from apps.documents.services import approve_publication, create_document, request_publication
from apps.taxonomy.models import DocumentSubcategory, DocumentType

User = get_user_model()


class AdministratorBootstrapTests(TestCase):
    def setUp(self):
        User.objects.all().delete()

    @mock.patch.dict("os.environ", {"DOCCONTROL_ADMIN_PASSWORD": "Senha-Forte-2026"})
    def test_bootstrap_creates_administrator_when_missing(self):
        user, created = ensure_administrator_user()

        self.assertTrue(created)
        self.assertIsNotNone(user)
        self.assertEqual(user.role, UserRole.ADMINISTRATOR)
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)

    @mock.patch.dict("os.environ", {"DOCCONTROL_ADMIN_PASSWORD": "Senha-Forte-2026"})
    def test_bootstrap_does_not_duplicate_existing_administrator(self):
        first_user, created = ensure_administrator_user()
        second_user, second_created = ensure_administrator_user()

        self.assertTrue(created)
        self.assertFalse(second_created)
        self.assertIsNone(second_user)
        self.assertEqual(User.objects.filter(role=UserRole.ADMINISTRATOR).count(), 1)
        self.assertEqual(User.objects.filter(pk=first_user.pk).count(), 1)

    @mock.patch.dict("os.environ", {}, clear=False)
    def test_bootstrap_skips_when_password_not_configured(self):
        os.environ.pop("DOCCONTROL_ADMIN_PASSWORD", None)

        user, created = ensure_administrator_user()

        self.assertFalse(created)
        self.assertIsNone(user)
        self.assertEqual(User.objects.filter(role=UserRole.ADMINISTRATOR).count(), 0)


class LoginViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="login-user",
            password="secret123",
            email="login-user@example.com",
            role=UserRole.ADMINISTRATOR,
        )
        self.operator = User.objects.create_user(
            username="documents-user",
            password="secret123",
            email="documents-user@example.com",
            role=UserRole.OPERATOR,
        )
        self.client = Client()
        self.document_type = DocumentType.objects.get(code="processos")
        self.subcategory = DocumentSubcategory.objects.get(
            document_type=self.document_type,
            name="Processos Operacionais",
        )

    def test_login_page_renders_custom_template(self):
        response = self.client.get(reverse("login"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "auth/pages/login_reference.html")
        self.assertContains(response, "Entrar")

    def test_login_redirects_authenticated_user_to_dashboard(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("login"))

        self.assertRedirects(response, "/app/")

    def test_valid_login_redirects_to_dashboard(self):
        response = self.client.post(
            reverse("login"),
            {"username": "login-user", "password": "secret123"},
        )

        self.assertRedirects(response, "/app/")

    def test_root_redirects_anonymous_user_to_login(self):
        response = self.client.get("/")

        self.assertRedirects(response, "/login/")

    def test_root_redirects_authenticated_user_to_dashboard(self):
        self.client.force_login(self.user)

        response = self.client.get("/")

        self.assertRedirects(response, "/app/")

    def test_dashboard_requires_authentication(self):
        response = self.client.get(reverse("dashboard-home"))

        self.assertRedirects(response, "/login/?next=/app/")

    def test_dashboard_renders_authenticated_template(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse("dashboard-home"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "app/pages/dashboard_home.html")
        self.assertContains(response, "Painel geral")
        self.assertContains(response, self.user.display_name)
        self.assertContains(response, "Sair do sistema")

    def test_documents_route_requires_authentication(self):
        response = self.client.get(reverse("documents-tree"))

        self.assertRedirects(response, "/login/?next=/app/documents/")

    def test_documents_route_renders_only_published_documents(self):
        published_document = create_document(
            title="Fluxo Publicado",
            document_type=self.document_type,
            subcategory=self.subcategory,
            content="Conteudo publicado",
            created_by=self.operator,
        )
        request_publication(document=published_document, requested_by=self.operator)
        approve_publication(document=published_document, decided_by=self.user)

        create_document(
            title="Fluxo em Rascunho",
            document_type=self.document_type,
            subcategory=self.subcategory,
            content="Conteudo interno",
            created_by=self.operator,
        )

        self.client.force_login(self.user)
        response = self.client.get(reverse("documents-tree"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "app/pages/documents_tree.html")
        self.assertContains(response, "Fluxo Publicado")
        self.assertNotContains(response, "Fluxo em Rascunho")
        self.assertContains(response, "/app/documents/")
        self.assertNotContains(response, 'aria-expanded="true"', html=False)
        self.assertContains(response, 'aria-expanded="false"', html=False)

    def test_internal_operator_sees_system_manager_navigation_link(self):
        self.client.force_login(self.operator)

        response = self.client.get(reverse("dashboard-home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "/app/system-manager/documents/")
