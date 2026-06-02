from datetime import timedelta

from django.db.models import Avg, Count, Sum, Q
from django.utils import timezone

from apps.core.models import ContentViewSession, ContentViewType


def _sessions_in_period(days: int):
    cutoff = timezone.now() - timedelta(days=days)
    return ContentViewSession.objects.filter(
        started_at__gte=cutoff,
        duration_seconds__isnull=False,
    )


def get_gestao_usage_report(*, days: int = 30, content_type: str = ""):
    qs = _sessions_in_period(days)
    if content_type and content_type in ContentViewType.values:
        qs = qs.filter(content_type=content_type)

    total_sessions = qs.count()
    agg = qs.aggregate(
        total_seconds=Sum("duration_seconds"),
        avg_seconds=Avg("duration_seconds"),
    )
    total_seconds = agg["total_seconds"] or 0
    avg_seconds = int(agg["avg_seconds"] or 0)

    top_content = list(
        qs.values("content_type", "content_id", "content_title")
        .annotate(
            total_seconds=Sum("duration_seconds"),
            session_count=Count("id"),
            avg_seconds=Avg("duration_seconds"),
        )
        .order_by("-total_seconds")[:10]
    )

    by_type = {}
    for ct in ContentViewType.values:
        ct_qs = qs.filter(content_type=ct)
        by_type[ct] = {
            "label": ContentViewType(ct).label,
            "session_count": ct_qs.count(),
            "total_seconds": ct_qs.aggregate(t=Sum("duration_seconds"))["t"] or 0,
        }

    return {
        "days": days,
        "content_type_filter": content_type,
        "total_sessions": total_sessions,
        "total_seconds": total_seconds,
        "avg_seconds": avg_seconds,
        "top_content": top_content,
        "by_type": by_type,
        "content_type_choices": [("", "Todos os tipos")] + list(ContentViewType.choices),
    }


def get_admin_usage_report(*, days: int = 30, group_id: int = None):
    qs = _sessions_in_period(days)

    if group_id:
        qs = qs.filter(user__content_groups__pk=group_id)

    total_sessions = qs.count()
    total_seconds = qs.aggregate(t=Sum("duration_seconds"))["t"] or 0

    top_users = list(
        qs.values("user__id", "user__full_name", "user__username")
        .annotate(
            session_count=Count("id"),
            total_seconds=Sum("duration_seconds"),
            avg_seconds=Avg("duration_seconds"),
        )
        .order_by("-total_seconds")[:20]
    )

    for u in top_users:
        u["display_name"] = u["user__full_name"] or u["user__username"]
        u["avg_minutes"] = int((u["avg_seconds"] or 0) // 60)
        u["total_minutes"] = int((u["total_seconds"] or 0) // 60)

    return {
        "days": days,
        "group_id_filter": group_id,
        "total_sessions": total_sessions,
        "total_minutes": int(total_seconds // 60),
        "top_users": top_users,
    }


def _seconds_to_display(seconds):
    if seconds is None:
        return "—"
    minutes, s = divmod(int(seconds), 60)
    if minutes >= 60:
        h, m = divmod(minutes, 60)
        return f"{h}h {m}min"
    if minutes > 0:
        return f"{minutes}min {s}s"
    return f"{s}s"


def enrich_top_content(top_content):
    for item in top_content:
        item["total_display"] = _seconds_to_display(item["total_seconds"])
        item["avg_display"] = _seconds_to_display(item["avg_seconds"])
        item["content_type_label"] = ContentViewType(item["content_type"]).label if item["content_type"] in ContentViewType.values else item["content_type"]
    return top_content
