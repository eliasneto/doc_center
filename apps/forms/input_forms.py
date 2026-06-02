from django import forms as django_forms

from apps.accounts.models import ContentGroup, Sector
from apps.forms.models import Form, FormFieldType
from apps.taxonomy.models import DocumentFolder


class FormMetaForm(django_forms.Form):
    title = django_forms.CharField(max_length=255, label="Titulo")
    description = django_forms.CharField(
        required=False,
        widget=django_forms.Textarea(attrs={"rows": 3}),
        label="Descricao",
    )
    sector = django_forms.ModelChoiceField(
        queryset=Sector.objects.none(),
        required=False,
        empty_label="Sem setor",
        label="Setor",
        help_text="Setor organizacional ao qual este formulario pertence.",
    )
    folder = django_forms.ModelChoiceField(
        queryset=DocumentFolder.objects.none(),
        required=False,
        empty_label="Sem pasta",
        label="Pasta",
    )
    access_groups = django_forms.ModelMultipleChoiceField(
        queryset=ContentGroup.objects.none(),
        required=False,
        widget=django_forms.CheckboxSelectMultiple,
        label="Grupos de acesso",
        help_text="Sem selecao = visivel para todos os usuarios autenticados.",
    )
    allow_multiple_responses = django_forms.BooleanField(
        required=False,
        label="Permitir multiplas respostas",
        help_text="Se ativado, o mesmo usuario pode responder mais de uma vez.",
    )

    def __init__(self, *args, **kwargs):
        self.instance = kwargs.pop("instance", None)
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        if user is not None:
            from apps.accounts.selectors import get_user_allowed_sectors
            self.fields["sector"].queryset = get_user_allowed_sectors(user)
        else:
            self.fields["sector"].queryset = Sector.objects.filter(is_active=True).order_by("sort_order", "name")
        self.fields["folder"].queryset = DocumentFolder.objects.filter(
            is_active=True
        ).order_by("sort_order", "name")
        self.fields["access_groups"].queryset = ContentGroup.objects.filter(
            is_active=True
        ).order_by("name")
        if self.instance:
            self.fields["access_groups"].initial = self.instance.access_groups.values_list(
                "pk", flat=True
            )


FIELD_TYPE_CHOICES = [("", "Selecione o tipo")] + list(FormFieldType.choices)
