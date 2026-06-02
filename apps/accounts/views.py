from django.conf import settings
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect
from django.urls import reverse
from django.views import View
from django.views.generic import TemplateView

from apps.accounts.forms import DocControlAuthenticationForm
from apps.accounts.models import UserRole
from apps.documents.models import Document, DocumentStatus
from apps.taxonomy.models import DocumentFolder


class RootRedirectView(View):
    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect(settings.LOGIN_REDIRECT_URL)
        return redirect(settings.LOGIN_URL)


class DocControlLoginView(LoginView):
    template_name = "auth/pages/login_reference.html"
    authentication_form = DocControlAuthenticationForm
    redirect_authenticated_user = True

    def get_success_url(self):
        return self.get_redirect_url() or settings.LOGIN_REDIRECT_URL

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "page_title": "Login | DocControl",
                "login_brand_primary": "doc",
                "login_brand_secondary": "control",
                "login_brand_accent": "secure",
                "login_eyebrow": "Sistema integrado",
                "login_title_top": "Gestao de",
                "login_title_emphasis": "Documentos",
                "login_description": (
                    "Acesse de forma centralizada a area segura do DocControl "
                    "e mantenha sua operacao organizada."
                ),
                "login_status": "Ambiente online e protegido",
                "login_heading": "Login",
                "login_subheading": "Informe suas credenciais para acessar o sistema.",
                "login_username_label": "Usuario do sistema",
                "login_password_label": "Senha de acesso",
                "login_submit_label": "Entrar no sistema",
                "login_footer": "DocControl secure access",
            }
        )
        return context


def build_navigation_sections(user):
    is_gestao = user.role in {UserRole.OPERATOR, UserRole.ANALYST, UserRole.ADMINISTRATOR}

    sections = [
        {
            "title": "Conteudo",
            "items": [
                {
                    "key": "dashboard",
                    "label": "Dashboard",
                    "url": reverse("dashboard-home"),
                    "icon": "layout-dashboard",
                },
                {
                    "key": "documents",
                    "label": "Documentos",
                    "url": reverse("documents-tree"),
                    "icon": "file-text",
                },
                {
                    "key": "forms",
                    "label": "Formulario",
                    "url": reverse("forms-home"),
                    "icon": "clipboard-list",
                },
                {
                    "key": "training",
                    "label": "Treinamento",
                    "url": reverse("training-home"),
                    "icon": "graduation-cap",
                },
            ],
        },
    ]

    if is_gestao:
        sections.append(
            {
                "title": "Gestao",
                "items": [
                    {
                        "key": "gestao",
                        "label": "Gestao",
                        "url": reverse("gestao-home"),
                        "icon": "settings-2",
                    },
                ],
            }
        )

    if user.role == UserRole.ADMINISTRATOR:
        sections.append(
            {
                "title": "Sistema",
                "items": [
                    {
                        "key": "admin",
                        "label": "Administrador",
                        "url": reverse("admin-home"),
                        "icon": "shield-check",
                    }
                ],
            }
        )

    return sections


def build_dashboard_cards(user):
    if user.role == UserRole.USER_FINAL:
        return [
            {
                "title": "Documentos publicados",
                "value": Document.objects.filter(status=DocumentStatus.PUBLISHED).count(),
                "icon": "PUB",
                "description": "Conteudos liberados para consulta no modulo Documentos.",
            },
            {
                "title": "Pastas ativas",
                "value": DocumentFolder.objects.filter(is_active=True).count(),
                "icon": "PAS",
                "description": "Estrutura de pastas disponivel para navegacao da documentacao.",
            },
        ]

    return [
        {
            "title": "Documentos publicados",
            "value": Document.objects.filter(status=DocumentStatus.PUBLISHED).count(),
            "icon": "PUB",
            "description": "Conteudos visiveis para os usuarios finais no modulo Documentos.",
        },
        {
            "title": "Rascunhos ativos",
            "value": Document.objects.filter(status=DocumentStatus.DRAFT).count(),
            "icon": "RAS",
            "description": "Documentos em construcao, revisao ou preparacao para publicacao.",
        },
        {
            "title": "Aguardando aprovacao",
            "value": Document.objects.filter(status=DocumentStatus.WAITING_APPROVAL).count(),
            "icon": "APR",
            "description": "Itens pendentes de publicacao ou retirada no fluxo editorial.",
        },
    ]


class DashboardHomeView(LoginRequiredMixin, TemplateView):
    template_name = "app/pages/dashboard_home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context.update(
            {
                "page_title": "Painel principal | DocControl",
                "topbar_eyebrow": "Area autenticada",
                "topbar_title": "Painel principal",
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
                "active_route": "dashboard",
                "dashboard_eyebrow": "Modulo Documentos",
                "dashboard_title": f"Painel geral, {user.display_name}",
                "dashboard_subtitle": (
                    "Acompanhe rapidamente o estado da documentacao corporativa, "
                    "os fluxos editoriais e os modulos previstos para a evolucao do DocControl."
                ),
                "dashboard_cards": build_dashboard_cards(user),
            }
        )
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
        "app_footer_note": "DocControl - plataforma interna de documentos",
        "current_user_name": user.display_name,
        "current_user_role": user.get_role_display(),
        "user_avatar_letter": user.display_name[:1].upper(),
        "logout_url": reverse("logout"),
        "navigation_sections": build_navigation_sections(user),
        "active_route": active_route,
    }




class AdminHomeView(LoginRequiredMixin, TemplateView):
    template_name = "app/pages/admin_home.html"

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if request.user.role != UserRole.ADMINISTRATOR:
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied("Apenas administradores podem acessar este modulo.")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            _base_context(
                self.request.user,
                active_route="admin",
                page_title="Administrador | DocControl",
                topbar_title="Administrador",
            )
        )
        return context
