from django.db.models import Q

from apps.accounts.models import ContentGroup, Sector


def filter_by_access_groups(queryset, user):
    """
    Filtra um queryset pelo acesso de grupos do usuario.

    Regra:
    - Conteudo sem grupos → invisivel para todos (exceto Administrador)
    - Conteudo com grupos → visivel apenas para membros de pelo menos um dos grupos
    """
    from apps.accounts.models import UserRole
    if user.role == UserRole.ADMINISTRATOR:
        return queryset

    user_group_ids = user.content_groups.filter(is_active=True).values_list("pk", flat=True)
    return queryset.filter(
        Q(access_groups__pk__in=user_group_ids)
    ).distinct()


def get_user_allowed_sectors(user):
    """
    Retorna os setores nos quais o usuario pode criar e editar documentos.

    Regra:
    - Administrador → todos os setores ativos
    - Operador / Analista → apenas os setores associados ao usuario
    - Usuario final → nenhum setor (nao cria documentos)
    """
    from apps.accounts.models import UserRole
    if user.role == UserRole.ADMINISTRATOR:
        return Sector.objects.filter(is_active=True).order_by("sort_order", "name")
    if user.role in {UserRole.OPERATOR, UserRole.ANALYST}:
        return user.sectors.filter(is_active=True).order_by("sort_order", "name")
    return Sector.objects.none()


def user_can_write_to_sector(user, sector) -> bool:
    """
    Verifica se o usuario tem permissao de criar/editar documentos no setor informado.
    Retorna True para Administrador (sem restricao de setor).
    """
    from apps.accounts.models import UserRole
    if sector is None:
        return True
    if user.role == UserRole.ADMINISTRATOR:
        return True
    if user.role in {UserRole.OPERATOR, UserRole.ANALYST}:
        return user.sectors.filter(pk=sector.pk, is_active=True).exists()
    return False


def list_active_content_groups():
    return ContentGroup.objects.filter(is_active=True).order_by("name")


def list_active_sectors():
    return Sector.objects.filter(is_active=True).order_by("sort_order", "name")
