from django.conf import settings
from django.db import models

from apps.accounts.models import ContentGroup, Sector
from apps.core.models import TimeStampedModel
from apps.taxonomy.models import DocumentFolder


class TrainingStatus(models.TextChoices):
    DRAFT = "rascunho", "Rascunho"
    PUBLISHED = "publicado", "Publicado"


class ModuleContentType(models.TextChoices):
    TEXT = "texto", "Texto"
    VIDEO = "video", "Video"
    PDF = "pdf", "PDF"


class Training(TimeStampedModel):
    title = models.CharField(max_length=255, verbose_name="Titulo")
    slug = models.SlugField(max_length=255, unique=True)
    description = models.TextField(blank=True, verbose_name="Descricao")
    sector = models.ForeignKey(
        Sector,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="trainings",
        verbose_name="Setor",
        help_text="Setor organizacional ao qual este treinamento pertence.",
    )
    folder = models.ForeignKey(
        DocumentFolder,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="trainings",
        verbose_name="Pasta",
    )
    access_groups = models.ManyToManyField(
        ContentGroup,
        blank=True,
        related_name="trainings",
        verbose_name="Grupos de acesso",
        help_text="Deixe em branco para todos os usuarios autenticados.",
    )
    status = models.CharField(
        max_length=20,
        choices=TrainingStatus.choices,
        default=TrainingStatus.DRAFT,
        verbose_name="Status",
    )
    estimated_duration_minutes = models.PositiveIntegerField(
        default=0,
        verbose_name="Duracao estimada (minutos)",
        help_text="Informe 0 para nao exibir duracao.",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_trainings",
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="updated_trainings",
    )

    class Meta:
        verbose_name = "Treinamento"
        verbose_name_plural = "Treinamentos"
        ordering = ("-created_at",)
        indexes = [
            models.Index(fields=("status",), name="training_status_idx"),
        ]

    def __str__(self):
        return self.title

    @property
    def module_count(self):
        return self.modules.count()

    @property
    def enrollment_count(self):
        return self.enrollments.count()

    @property
    def completion_count(self):
        return self.enrollments.filter(completed_at__isnull=False).count()


class TrainingModule(models.Model):
    training = models.ForeignKey(Training, on_delete=models.CASCADE, related_name="modules")
    title = models.CharField(max_length=255, verbose_name="Titulo do modulo")
    content_type = models.CharField(
        max_length=10,
        choices=ModuleContentType.choices,
        default=ModuleContentType.TEXT,
        verbose_name="Tipo de conteudo",
    )
    content = models.TextField(
        verbose_name="Conteudo",
        help_text="HTML para texto, URL para video ou PDF.",
    )
    sort_order = models.PositiveIntegerField(default=0, verbose_name="Ordem")

    class Meta:
        verbose_name = "Modulo do treinamento"
        verbose_name_plural = "Modulos do treinamento"
        ordering = ("sort_order",)

    def __str__(self):
        return f"{self.training.title} — {self.title}"

    @property
    def is_video(self):
        return self.content_type == ModuleContentType.VIDEO

    @property
    def is_pdf(self):
        return self.content_type == ModuleContentType.PDF

    @property
    def is_text(self):
        return self.content_type == ModuleContentType.TEXT

    @property
    def video_embed_url(self):
        url = self.content.strip()
        if "youtube.com/watch?v=" in url:
            video_id = url.split("v=")[-1].split("&")[0]
            return f"https://www.youtube.com/embed/{video_id}"
        if "youtu.be/" in url:
            video_id = url.split("youtu.be/")[-1].split("?")[0]
            return f"https://www.youtube.com/embed/{video_id}"
        if "vimeo.com/" in url:
            video_id = url.split("vimeo.com/")[-1].split("?")[0]
            return f"https://player.vimeo.com/video/{video_id}"
        return url


class TrainingEnrollment(TimeStampedModel):
    training = models.ForeignKey(Training, on_delete=models.CASCADE, related_name="enrollments")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="training_enrollments",
    )
    enrolled_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    progress_percent = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = "Inscricao em treinamento"
        verbose_name_plural = "Inscricoes em treinamento"
        unique_together = ("training", "user")
        ordering = ("-enrolled_at",)

    def __str__(self):
        return f"{self.user.display_name} — {self.training.title}"

    @property
    def is_complete(self):
        return self.completed_at is not None


class TrainingModuleCompletion(models.Model):
    enrollment = models.ForeignKey(
        TrainingEnrollment,
        on_delete=models.CASCADE,
        related_name="completions",
    )
    module = models.ForeignKey(
        TrainingModule,
        on_delete=models.CASCADE,
        related_name="completions",
    )
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Conclusao de modulo"
        verbose_name_plural = "Conclusoes de modulos"
        unique_together = ("enrollment", "module")

    def __str__(self):
        return f"{self.enrollment.user.display_name} concluiu {self.module.title}"
