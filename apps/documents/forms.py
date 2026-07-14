from django import forms

from apps.accounts.models import ContentGroup, Sector
from apps.documents.rich_text import sanitize_html_content
from apps.documents.models import Document
from apps.taxonomy.models import DocumentFolder


def _linkable_forms_queryset():
    from apps.forms.models import Form as DocForm, FormStatus
    return DocForm.objects.filter(status=FormStatus.PUBLISHED).order_by("title")


def _active_users_queryset():
    from django.contrib.auth import get_user_model
    User = get_user_model()
    return User.objects.filter(is_active=True).order_by("full_name", "username")


class DocumentAdminForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = (
            "title",
            "document_code",
            "description",
            "sector",
            "folder",
            "owner",
            "tags",
            "expires_at",
            "review_at",
            "require_acceptance",
            "linked_form",
            "access_groups",
            "current_content",
            "status",
            "pending_action",
            "slug",
            "published_at",
            "publication_requested_at",
            "created_by",
            "updated_by",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["sector"].queryset = Sector.objects.filter(
            is_active=True
        ).order_by("sort_order", "name")
        self.fields["sector"].empty_label = "Sem setor"
        self.fields["folder"].queryset = DocumentFolder.objects.filter(
            is_active=True
        ).order_by("sort_order", "name")
        self.fields["folder"].empty_label = "Sem pasta"


class SystemManagerDocumentForm(forms.Form):
    # ── Identificação ────────────────────────────────────────────
    title = forms.CharField(max_length=255, label="Titulo")
    document_code = forms.CharField(
        max_length=50,
        required=False,
        label="Codigo do documento",
        help_text="Ex: PO-001, IT-023, PR-005. Deixe em branco para nao usar codigo.",
    )
    description = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"rows": 3}),
        label="Descricao / Resumo",
        help_text="Resumo curto que aparece nas listagens e na arvore de documentos.",
    )

    # ── Classificação ─────────────────────────────────────────────
    sector = forms.ModelChoiceField(
        queryset=Sector.objects.none(),
        required=False,
        empty_label="Sem setor",
        label="Setor",
    )
    folder = forms.ModelChoiceField(
        queryset=DocumentFolder.objects.none(),
        required=False,
        empty_label="Sem pasta",
        label="Pasta",
    )
    # ── Controle ──────────────────────────────────────────────────
    expires_at = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
        label="Data de validade",
        help_text="Quando o documento expira. Exibe badge 'Vencido' ao ultrapassar.",
    )
    review_at = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
        label="Data de revisao",
        help_text="Data programada para revisao periodica.",
    )
    tags = forms.CharField(
        max_length=500,
        required=False,
        label="Etiquetas de cor",
        widget=forms.HiddenInput(attrs={"data-tags-input": "true"}),
    )

    # ── Acesso ────────────────────────────────────────────────────
    access_groups = forms.ModelMultipleChoiceField(
        queryset=ContentGroup.objects.none(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label="Grupos de acesso",
        help_text="Sem selecao = visivel para todos os usuarios autenticados.",
    )

    # ── Aceite ────────────────────────────────────────────────────
    require_acceptance = forms.BooleanField(
        required=False,
        label="Exigir aceite de leitura",
        help_text="O usuario precisa confirmar a leitura ao acessar o documento publicado.",
    )
    linked_form = forms.ModelChoiceField(
        queryset=None,
        required=False,
        empty_label="Sem formulario vinculado",
        label="Formulario vinculado",
        help_text="O usuario responde este formulario para confirmar a leitura. Substitui o botao simples de aceite.",
    )

    # ── Editor ────────────────────────────────────────────────────
    editor_mode = forms.CharField(required=False, initial="visual", widget=forms.HiddenInput())
    content = forms.CharField(required=False, widget=forms.Textarea)

    def __init__(self, *args, **kwargs):
        self.instance = kwargs.pop("instance", None)
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

        # Setores filtrados pelo usuário
        if user is not None:
            from apps.accounts.selectors import get_user_allowed_sectors
            self.fields["sector"].queryset = get_user_allowed_sectors(user)
        else:
            self.fields["sector"].queryset = Sector.objects.filter(
                is_active=True
            ).order_by("sort_order", "name")

        self.fields["folder"].queryset = DocumentFolder.objects.filter(
            is_active=True
        ).order_by("sort_order", "name")
        self.fields["access_groups"].queryset = ContentGroup.objects.filter(
            is_active=True
        ).order_by("name")
        self.fields["linked_form"].queryset = _linkable_forms_queryset()

        self.fields["content"].widget.attrs.update({
            "data-sm-editor-input": "true",
            "hidden": "hidden",
            "aria-hidden": "true",
            "tabindex": "-1",
        })
        self.fields["editor_mode"].widget.attrs["data-sm-editor-mode-input"] = "true"

    def clean_content(self):
        return sanitize_html_content(self.cleaned_data.get("content", ""))
