from django import forms
from django.contrib.auth.password_validation import validate_password

from apps.accounts.models import ContentGroup, Sector, User, UserRole
from apps.taxonomy.models import DocumentFolder


class DocumentFolderForm(forms.ModelForm):
    class Meta:
        model = DocumentFolder
        fields = ("name", "description", "parent", "sort_order", "is_active")
        labels = {
            "name": "Nome da pasta",
            "description": "Descricao",
            "parent": "Pasta pai",
            "sort_order": "Ordem de exibicao",
            "is_active": "Ativa",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Exclui a pasta atual e suas descendentes das opções de pai
        qs = DocumentFolder.objects.filter(is_active=True).order_by("sort_order", "name")
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        self.fields["parent"].queryset = qs
        self.fields["parent"].empty_label = "Sem pasta pai (pasta raiz)"
        self.fields["parent"].required = False


class SectorForm(forms.ModelForm):
    members = forms.ModelMultipleChoiceField(
        queryset=User.objects.none(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label="Membros",
        help_text="Selecione os usuarios que podem criar documentos neste setor.",
    )

    class Meta:
        model = Sector
        fields = ("name", "description", "is_active", "sort_order")
        labels = {
            "name": "Nome do setor",
            "description": "Descricao",
            "is_active": "Ativo",
            "sort_order": "Ordem de exibicao",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["members"].queryset = (
            User.objects.filter(is_active=True).order_by("full_name", "username")
        )
        if self.instance.pk:
            self.fields["members"].initial = self.instance.members.values_list("pk", flat=True)

    def save(self, commit=True):
        instance = super().save(commit=commit)
        if commit:
            instance.members.set(self.cleaned_data.get("members") or [])
        return instance


class ContentGroupForm(forms.ModelForm):
    members = forms.ModelMultipleChoiceField(
        queryset=User.objects.none(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label="Membros",
        help_text="Selecione os usuarios que pertencem a este grupo.",
    )

    class Meta:
        model = ContentGroup
        fields = ("name", "description", "is_active")
        labels = {
            "name": "Nome do grupo",
            "description": "Descricao",
            "is_active": "Ativo",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["members"].queryset = (
            User.objects.filter(is_active=True).order_by("full_name", "username")
        )
        if self.instance.pk:
            self.fields["members"].initial = self.instance.members.values_list("pk", flat=True)

    def save(self, commit=True):
        instance = super().save(commit=commit)
        if commit:
            instance.members.set(self.cleaned_data.get("members") or [])
        return instance


class UserCreateForm(forms.ModelForm):
    password = forms.CharField(
        label="Senha",
        widget=forms.PasswordInput,
        help_text="Minimo 8 caracteres, sem ser inteiramente numerica ou muito comum.",
    )
    password_confirm = forms.CharField(
        label="Confirmar senha",
        widget=forms.PasswordInput,
    )
    content_groups = forms.ModelMultipleChoiceField(
        queryset=ContentGroup.objects.none(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label="Grupos de acesso",
        help_text="Grupos aos quais este usuario pertence.",
    )

    class Meta:
        model = User
        fields = ("username", "full_name", "email", "role", "is_active")
        labels = {
            "username": "Nome de usuario",
            "full_name": "Nome completo",
            "email": "E-mail",
            "role": "Perfil",
            "is_active": "Ativo",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].required = False
        self.fields["email"].help_text = "Opcional."
        self.fields["content_groups"].queryset = ContentGroup.objects.filter(
            is_active=True
        ).order_by("name")
        self.fields["role"].choices = [
            (value, label) for value, label in UserRole.choices
        ]

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")
        if password and password_confirm and password != password_confirm:
            raise forms.ValidationError("As senhas nao coincidem.")
        if password:
            validate_password(password)
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
            user.content_groups.set(self.cleaned_data.get("content_groups") or [])
        return user


class UserEditForm(forms.ModelForm):
    new_password = forms.CharField(
        label="Nova senha",
        widget=forms.PasswordInput,
        required=False,
        help_text="Deixe em branco para manter a senha atual.",
    )
    new_password_confirm = forms.CharField(
        label="Confirmar nova senha",
        widget=forms.PasswordInput,
        required=False,
    )
    sectors = forms.ModelMultipleChoiceField(
        queryset=Sector.objects.none(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label="Setores",
        help_text="Setores nos quais este usuario pode criar e editar documentos.",
    )
    content_groups = forms.ModelMultipleChoiceField(
        queryset=ContentGroup.objects.none(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label="Grupos de acesso",
        help_text="Grupos que definem o que este usuario pode visualizar.",
    )

    class Meta:
        model = User
        fields = ("full_name", "email", "role", "is_active")
        labels = {
            "full_name": "Nome completo",
            "email": "E-mail",
            "role": "Perfil",
            "is_active": "Ativo",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].required = False
        self.fields["email"].help_text = "Opcional."
        self.fields["sectors"].queryset = Sector.objects.filter(
            is_active=True
        ).order_by("sort_order", "name")
        self.fields["content_groups"].queryset = ContentGroup.objects.filter(
            is_active=True
        ).order_by("name")
        if self.instance.pk:
            self.fields["sectors"].initial = self.instance.sectors.values_list("pk", flat=True)
            self.fields["content_groups"].initial = self.instance.content_groups.values_list(
                "pk", flat=True
            )

    def clean(self):
        cleaned_data = super().clean()
        new_password = cleaned_data.get("new_password")
        new_password_confirm = cleaned_data.get("new_password_confirm")
        if new_password or new_password_confirm:
            if new_password != new_password_confirm:
                raise forms.ValidationError("As senhas nao coincidem.")
            validate_password(new_password)
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        new_password = self.cleaned_data.get("new_password")
        if new_password:
            user.set_password(new_password)
        if commit:
            user.save()
            user.sectors.set(self.cleaned_data.get("sectors") or [])
            user.content_groups.set(self.cleaned_data.get("content_groups") or [])
        return user
