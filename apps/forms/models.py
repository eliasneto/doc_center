from django.conf import settings
from django.db import models

from apps.accounts.models import ContentGroup, Sector
from apps.core.models import TimeStampedModel
from apps.taxonomy.models import DocumentFolder


class FormStatus(models.TextChoices):
    DRAFT = "rascunho", "Rascunho"
    PUBLISHED = "publicado", "Publicado"


class FormFieldType(models.TextChoices):
    TEXT = "texto", "Texto"
    NUMBER = "numero", "Numero"
    DATE = "data", "Data"
    SINGLE_CHOICE = "selecao_unica", "Selecao unica"
    MULTIPLE_CHOICE = "multipla_escolha", "Multipla escolha"


class Form(TimeStampedModel):
    title = models.CharField(max_length=255, verbose_name="Titulo")
    slug = models.SlugField(max_length=255, unique=True)
    description = models.TextField(blank=True, verbose_name="Descricao")
    sector = models.ForeignKey(
        Sector,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="forms",
        verbose_name="Setor",
        help_text="Setor organizacional ao qual este formulario pertence.",
    )
    folder = models.ForeignKey(
        DocumentFolder,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="forms",
        verbose_name="Pasta",
    )
    access_groups = models.ManyToManyField(
        ContentGroup,
        blank=True,
        related_name="forms",
        verbose_name="Grupos de acesso",
        help_text="Deixe em branco para todos os usuarios autenticados.",
    )
    status = models.CharField(
        max_length=20,
        choices=FormStatus.choices,
        default=FormStatus.DRAFT,
        verbose_name="Status",
    )
    allow_multiple_responses = models.BooleanField(
        default=False,
        verbose_name="Permitir multiplas respostas",
        help_text="Se ativado, um usuario pode responder este formulario mais de uma vez.",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_forms",
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="updated_forms",
    )

    class Meta:
        verbose_name = "Formulario"
        verbose_name_plural = "Formularios"
        ordering = ("-created_at",)
        indexes = [
            models.Index(fields=("status",), name="docforms_status_idx"),
            models.Index(fields=("created_by", "status"), name="docforms_creator_status_idx"),
        ]

    def __str__(self):
        return self.title

    @property
    def response_count(self):
        return self.responses.filter(is_complete=True).count()


class FormField(models.Model):
    form = models.ForeignKey(Form, on_delete=models.CASCADE, related_name="fields")
    label = models.CharField(max_length=255, verbose_name="Pergunta")
    field_type = models.CharField(
        max_length=20,
        choices=FormFieldType.choices,
        verbose_name="Tipo de campo",
    )
    is_required = models.BooleanField(default=True, verbose_name="Obrigatorio")
    sort_order = models.PositiveIntegerField(default=0, verbose_name="Ordem")
    options = models.JSONField(
        default=list,
        blank=True,
        verbose_name="Opcoes",
        help_text="Lista de opcoes (apenas para selecao unica e multipla escolha).",
    )

    class Meta:
        verbose_name = "Campo do formulario"
        verbose_name_plural = "Campos do formulario"
        ordering = ("sort_order",)

    def __str__(self):
        return f"{self.form.title} — {self.label}"

    @property
    def is_choice_type(self):
        return self.field_type in {
            FormFieldType.SINGLE_CHOICE,
            FormFieldType.MULTIPLE_CHOICE,
        }


class FormResponse(TimeStampedModel):
    form = models.ForeignKey(Form, on_delete=models.CASCADE, related_name="responses")
    responded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="form_responses",
    )
    responded_at = models.DateTimeField(auto_now_add=True)
    is_complete = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Resposta"
        verbose_name_plural = "Respostas"
        ordering = ("-responded_at",)
        indexes = [
            models.Index(fields=("form", "-responded_at"), name="docforms_response_form_idx"),
            models.Index(fields=("responded_by", "form"), name="docforms_response_user_idx"),
        ]

    def __str__(self):
        return f"{self.form.title} — {self.responded_by.display_name}"


class FormResponseAnswer(models.Model):
    response = models.ForeignKey(FormResponse, on_delete=models.CASCADE, related_name="answers")
    field = models.ForeignKey(FormField, on_delete=models.PROTECT, related_name="answers")
    value = models.TextField(blank=True)

    class Meta:
        verbose_name = "Resposta de campo"
        verbose_name_plural = "Respostas de campos"

    def __str__(self):
        return f"{self.field.label}: {self.value[:60]}"
