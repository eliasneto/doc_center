import json

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from apps.core.models import ContentViewSession, ContentViewType


@login_required
@require_POST
def session_start(request):
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        return JsonResponse({"error": "Payload invalido."}, status=400)

    content_type = data.get("content_type", "")
    content_id = data.get("content_id")
    content_title = data.get("content_title", "")

    if content_type not in ContentViewType.values:
        return JsonResponse({"error": "Tipo de conteudo invalido."}, status=400)
    if not content_id:
        return JsonResponse({"error": "content_id obrigatorio."}, status=400)

    session = ContentViewSession.objects.create(
        user=request.user,
        content_type=content_type,
        content_id=int(content_id),
        content_title=content_title[:255],
        last_heartbeat_at=timezone.now(),
    )
    return JsonResponse({"session_id": session.pk, "started_at": session.started_at.isoformat()})


@login_required
@require_POST
def session_end(request, session_id):
    session = get_object_or_404(ContentViewSession, pk=session_id, user=request.user)
    if session.ended_at:
        return JsonResponse({"status": "already_ended"})

    try:
        data = json.loads(request.body) if request.body else {}
    except (json.JSONDecodeError, ValueError):
        data = {}

    now = timezone.now()
    ended_at = now
    if data.get("ended_at"):
        try:
            from datetime import datetime
            ended_at = datetime.fromisoformat(data["ended_at"].replace("Z", "+00:00"))
        except (ValueError, AttributeError):
            ended_at = now

    duration = max(0, int((ended_at - session.started_at).total_seconds()))
    session.ended_at = ended_at
    session.duration_seconds = duration
    session.is_complete = True
    session.save(update_fields=["ended_at", "duration_seconds", "is_complete"])
    return JsonResponse({"status": "ended", "duration_seconds": duration})


@login_required
@require_POST
def session_heartbeat(request, session_id):
    session = get_object_or_404(ContentViewSession, pk=session_id, user=request.user)
    if session.ended_at:
        return JsonResponse({"status": "already_ended"})
    session.last_heartbeat_at = timezone.now()
    session.save(update_fields=["last_heartbeat_at"])
    return JsonResponse({"status": "ok"})
