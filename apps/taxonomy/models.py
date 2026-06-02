from django.db import models

from apps.core.models import TimeStampedModel


class DocumentFolder(TimeStampedModel):
    parent = models.ForeignKey(
        "self",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="children",
        verbose_name="Pasta pai",
    )
    name = models.CharField(max_length=150, verbose_name="Nome")
    description = models.TextField(blank=True, verbose_name="Descricao")
    sort_order = models.PositiveIntegerField(default=0, verbose_name="Ordem")
    is_active = models.BooleanField(default=True, verbose_name="Ativa")
    is_system = models.BooleanField(default=False, verbose_name="Sistema")

    class Meta:
        verbose_name = "Pasta de documentos"
        verbose_name_plural = "Pastas de documentos"
        ordering = ("sort_order", "name")
        constraints = [
            models.UniqueConstraint(
                fields=("parent", "name"),
                name="taxonomy_folder_unique_name_per_parent",
                condition=models.Q(parent__isnull=False),
            ),
            models.UniqueConstraint(
                fields=("name",),
                name="taxonomy_folder_unique_root_name",
                condition=models.Q(parent__isnull=True),
            ),
        ]
        indexes = [
            models.Index(
                fields=("parent", "is_active", "sort_order"),
                name="taxonomy_folder_tree_idx",
            ),
        ]

    def __str__(self):
        return self.get_full_path()

    def get_full_path(self):
        parts = [self.name]
        current = self
        depth = 0
        while current.parent_id and depth < 10:
            current = current.parent
            parts.insert(0, current.name)
            depth += 1
        return " / ".join(parts)

    @property
    def is_root(self):
        return self.parent_id is None
