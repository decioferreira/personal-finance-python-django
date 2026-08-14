from django.conf import settings
from django.db import models


class Category(models.Model):
    """A user-defined spending category, e.g. "Food" or "Transport"."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='categories',
    )
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'name'],
                name='unique_category_name_per_user',
            ),
        ]
        ordering = ['name']

    def __str__(self) -> str:
        return self.name
