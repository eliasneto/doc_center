from django.conf import settings
from django.db import models

from apps.accounts.models import ContentGroup, Sector
from apps.core.models import TimeStampedModel
from apps.taxonomy.models import DocumentFolder


class DocumentStatus(models.TextChoices):
    DRAFT = "rascunho", "Rascunho"
    WAITING_APPROVAL = "aguardando_aprovacao", "Aguardando aprovacao"
    PUBLISHED = "publicado", "Publicado"


class DocumentPendingAction(models.TextChoices):
    NONE = "", "Sem acao pendente"
    PUBLICATION = "publication", "Aguardando publicacao"
    UNPUBLISH = "unpublish", "Aguardando retirada de publicacao"


class WorkflowAction(models.TextChoices):
    CREATE = "create", "Criacao"
    EDIT_DRAFT = "edit_draft", "Edicao de rascunho"
    REQUEST_PUBLICATION = "request_publication", "Solicitar publicacao"
    APPROVE_PUBLICATION = "approve_publication", "Aprovar publicacao"
    REQUEST_UNPUBLISH = "request_unpublish", "Solicitar retirada de publicacao"
    APPROVE_UNPUBLISH = "approve_unpublish", "Aprovar retirada de publicacao"


class Document(TimeStampedModel):
    title = models.CharField(max_length=255, verbose_name="Titulo")
    slug = models.SlugField(max_length=255, unique=True)
    document_code = models.CharField(
        max_length=50,
        blank=True,
        verbose_name="Codigo do documento",
        help_text="Identificador formal do documento. Ex: PO-001, IT-023, PR-005.",
    )
    description = models.TextField(
        blank=True,
        verbose_name="Descricao / Resumo",
        help_text="Resumo curto do documento. Aparece nas listagens e na arvore.",
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="owned_documents",
        null=True,
        blank=True,
        verbose_name="Responsavel",
        help_text="Pessoa responsavel por manter este documento atualizado.",
    )
    tags = models.CharField(
        max_length=500,
        blank=True,
        verbose_name="Tags",
        help_text="Palavras-chave separadas por virgula. Ex: seguranca, ti, procedimento.",
    )
    expires_at = models.DateField(
        null=True,
        blank=True,
        verbose_name="Data de validade",
        help_text="Data em que o documento expira. Exibe badge 'Vencido' ao ultrapassar.",
    )
    review_at = models.DateField(
        null=True,
        blank=True,
        verbose_name="Data de revisao",
        help_text="Data programada para revisao periodica do documento.",
    )
    sector = models.ForeignKey(
        Sector,
        on_delete=models.PROTECT,
        related_name="documents",
        null=True,
        blank=True,
        verbose_name="Setor",
        help_text="Setor organizacional ao qual este documento pertence.",
    )
    folder = models.ForeignKey(
        DocumentFolder,
        on_delete=models.PROTECT,
        related_name="documents",
        null=True,
        blank=True,
        verbose_name="Pasta",
    )
    require_acceptance = models.BooleanField(
        default=False,
        verbose_name="Exigir aceite",
        help_text="Se ativado, o usuario precisa confirmar a leitura ao acessar o documento publicado.",
    )
    linked_form = models.ForeignKey(
        "docforms.Form",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="linked_documents",
        verbose_name="Formulario vinculado",
        help_text="Formulario que o usuario deve responder para confirmar a leitura. Substitui o botao simples de aceite.",
    )
    status = models.CharField(
        max_length=30,
        choices=DocumentStatus.choices,
        default=DocumentStatus.DRAFT,
    )
    pending_action = models.CharField(
        max_length=20,
        choices=DocumentPendingAction.choices,
        blank=True,
        default=DocumentPendingAction.NONE,
    )
    access_groups = models.ManyToManyField(
        ContentGroup,
        blank=True,
        related_name="documents",
        verbose_name="Grupos de acesso",
        help_text="Deixe em branco para que todos os usuarios autenticados possam visualizar.",
    )
    current_content = models.TextField(blank=True, default="")
    last_published_version = models.ForeignKey(
        "documents.DocumentVersion",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
    )
    publication_requested_at = models.DateTimeField(null=True, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_documents",
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="updated_documents",
    )

    class Meta:
        verbose_name = "Documento"
        verbose_name_plural = "Documentos"
        ordering = ("title",)
        indexes = [
            models.Index(fields=("status",), name="documents_status_idx"),
            models.Index(fields=("sector", "status"), name="documents_sector_status_idx"),
            models.Index(fields=("folder", "status"), name="documents_folder_status_idx"),
            models.Index(fields=("published_at",), name="documents_published_at_idx"),
        ]

    def __str__(self):
        return self.title

    @property
    def current_version_label(self):
        if self.last_published_version_id:
            return self.last_published_version.version_label
        return "-"


class DocumentVersion(TimeStampedModel):
    document = models.ForeignKey(
        Document,
        on_delete=models.CASCADE,
        related_name="versions",
    )
    version_major = models.PositiveIntegerField()
    version_minor = models.PositiveIntegerField()
    content_snapshot = models.TextField()
    change_summary = models.TextField(blank=True)
    is_major_change = models.BooleanField(default=False)
    published_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="published_document_versions",
    )
    published_at = models.DateTimeField()

    class Meta:
        verbose_name = "Versao de documento"
        verbose_name_plural = "Versoes de documento"
        ordering = ("-published_at", "-id")
        constraints = [
            models.UniqueConstraint(
                fields=("document", "version_major", "version_minor"),
                name="documents_version_unique_per_document",
            ),
        ]
        indexes = [
            models.Index(fields=("document", "-published_at"), name="documents_version_history_idx"),
        ]

    def __str__(self):
        return f"{self.document.title} v{self.version_label}"

    @property
    def version_label(self):
        return f"{self.version_major}.{self.version_minor}"


class DocumentWorkflowEvent(TimeStampedModel):
    document = models.ForeignKey(
        Document,
        on_delete=models.CASCADE,
        related_name="workflow_events",
    )
    action = models.CharField(max_length=40, choices=WorkflowAction.choices)
    from_status = models.CharField(max_length=30, choices=DocumentStatus.choices, blank=True)
    to_status = models.CharField(max_length=30, choices=DocumentStatus.choices)
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="requested_document_events",
    )
    decided_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="decided_document_events",
        null=True,
        blank=True,
    )
    note = models.TextField(blank=True)

    class Meta:
        verbose_name = "Evento de workflow"
        verbose_name_plural = "Eventos de workflow"
        ordering = ("-created_at", "-id")
        indexes = [
            models.Index(fields=("document", "-created_at"), name="documents_workflow_history_idx"),
        ]

    def __str__(self):
        return f"{self.document.title} - {self.get_action_display()}"


class DocumentAcceptance(models.Model):
    """Registra que um usuário leu e aceitou uma versão específica de um documento."""
    document = models.ForeignKey(
        Document,
        on_delete=models.CASCADE,
        related_name="acceptances",
    )
    document_version = models.ForeignKey(
        DocumentVersion,
        on_delete=models.CASCADE,
        related_name="acceptances",
        help_text="Versao publicada no momento do aceite. Reset automatico ao republicar.",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="document_acceptances",
    )
    accepted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Aceite de documento"
        verbose_name_plural = "Aceites de documento"
        unique_together = ("document_version", "user")
        ordering = ("-accepted_at",)
        indexes = [
            models.Index(
                fields=("document", "user"),
                name="doc_acceptance_user_idx",
            ),
        ]

    def __str__(self):
        return f"{self.user} aceitou {self.document.title} v{self.document_version.version_label}"
