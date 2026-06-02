from django.conf import settings
from django.db import models


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class ContentViewType(models.TextChoices):
    DOCUMENT = "documento", "Documento"
    FORM = "formulario", "Formulario"
    TRAINING = "treinamento", "Treinamento"


class ContentViewSession(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="view_sessions",
    )
    content_type = models.CharField(
        max_length=20,
        choices=ContentViewType.choices,
        verbose_name="Tipo de conteudo",
    )
    content_id = models.PositiveIntegerField(verbose_name="ID do conteudo")
    content_title = models.CharField(max_length=255, verbose_name="Titulo do conteudo")
    started_at = models.DateTimeField(auto_now_add=True)
    last_heartbeat_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    duration_seconds = models.PositiveIntegerField(null=True, blank=True)
    is_complete = models.BooleanField(
        default=False,
        help_text="True = encerrada normalmente; False = encerrada por timeout ou abandono.",
    )

    class Meta:
        verbose_name = "Sessao de visualizacao"
        verbose_name_plural = "Sessoes de visualizacao"
        ordering = ("-started_at",)
        indexes = [
            models.Index(
                fields=("user", "content_type", "started_at"),
                name="core_session_user_type_idx",
            ),
            models.Index(
                fields=("content_type", "content_id", "started_at"),
                name="core_session_content_idx",
            ),
            models.Index(
                fields=("ended_at", "last_heartbeat_at"),
                name="core_session_timeout_idx",
            ),
        ]

    def __str__(self):
        return f"{self.user} — {self.content_title} ({self.started_at:%d/%m/%Y %H:%M})"

    @property
    def duration_display(self):
        if self.duration_seconds is None:
            return "Em andamento"
        minutes, seconds = divmod(self.duration_seconds, 60)
        if minutes >= 60:
            hours, minutes = divmod(minutes, 60)
            return f"{hours}h {minutes}min"
        if minutes > 0:
            return f"{minutes}min {seconds}s"
        return f"{seconds}s"
