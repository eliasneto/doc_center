from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.urls import reverse
from django.views.generic import TemplateView

from apps.accounts.models import ContentGroup, UserRole
from apps.accounts.views import build_navigation_sections
from apps.core.reports import enrich_top_content, get_admin_usage_report, get_gestao_usage_report


def _base_ctx(user, *, active_route, page_title, topbar_title, gestao_active_sub=""):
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


class GestaoUsageReportView(LoginRequiredMixin, TemplateView):
    template_name = "app/pages/gestao_usage_report.html"

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if request.user.role == UserRole.USER_FINAL:
            raise PermissionDenied("Usuarios finais nao podem acessar relatorios.")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        days = int(self.request.GET.get("days", 30))
        content_type = self.request.GET.get("content_type", "")
        report = get_gestao_usage_report(days=days, content_type=content_type)
        report["top_content"] = enrich_top_content(report["top_content"])
        context.update(_base_ctx(user, active_route="gestao",
            page_title="Relatorio de uso | Gestao", topbar_title="Gestao",
            gestao_active_sub=""))
        context.update(report)
        context["day_options"] = [
            {"value": 7, "label": "Ultimos 7 dias"},
            {"value": 30, "label": "Ultimos 30 dias"},
            {"value": 90, "label": "Ultimos 90 dias"},
        ]
        context["report_url"] = reverse("gestao-usage-report")
        return context


class AdminUsageReportView(LoginRequiredMixin, TemplateView):
    template_name = "app/pages/admin_usage_report.html"

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if request.user.role != UserRole.ADMINISTRATOR:
            raise PermissionDenied("Apenas administradores podem acessar este relatorio.")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        days = int(self.request.GET.get("days", 30))
        group_id_raw = self.request.GET.get("group", "")
        group_id = int(group_id_raw) if group_id_raw.isdigit() else None
        report = get_admin_usage_report(days=days, group_id=group_id)
        groups = ContentGroup.objects.filter(is_active=True).order_by("name")
        context.update(_base_ctx(user, active_route="admin",
            page_title="Relatorio de uso | Administrador", topbar_title="Administrador"))
        context.update(report)
        context["day_options"] = [
            {"value": 7, "label": "Ultimos 7 dias"},
            {"value": 30, "label": "Ultimos 30 dias"},
            {"value": 90, "label": "Ultimos 90 dias"},
        ]
        context["group_options"] = [{"value": "", "label": "Todos os grupos"}] + [
            {"value": g.pk, "label": g.name} for g in groups
        ]
        context["report_url"] = reverse("admin-usage-report")
        context["admin_home_url"] = reverse("admin-home")
        return context
