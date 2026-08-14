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


class SpendingEntry(models.Model):
    """A single expense: an amount spent on a date, in a category."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='spending_entries',
    )
    date = models.DateField()
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.CharField(max_length=255)
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='spending_entries',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount__gt=0),
                name='spending_entry_amount_must_be_positive',
                violation_error_message='Amount must be greater than zero.',
            ),
        ]
        indexes = [
            models.Index(fields=['user', 'date']),
        ]
        ordering = ['-date']

    def __str__(self) -> str:
        return f'{self.description} ({self.amount})'


class MonthlyIncome(models.Model):
    """A user's total income for one calendar month.

    `month` is stored as the first day of the month (e.g. 2026-08-01)
    rather than adding separate year/month integer fields. This lets it
    reuse DateField's validation/comparison/lookups directly, and keeps
    it directly comparable to SpendingEntry.date without translation.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='monthly_incomes',
    )
    month = models.DateField()
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'month'],
                name='unique_monthly_income_per_user_per_month',
            ),
            models.CheckConstraint(
                condition=models.Q(amount__gte=0),
                name='monthly_income_amount_must_not_be_negative',
                violation_error_message='Income cannot be negative.',
            ),
            models.CheckConstraint(
                condition=models.Q(month__day=1),
                name='monthly_income_month_must_be_first_of_month',
                violation_error_message='Month must be the first day of a calendar month.',
            ),
        ]
        ordering = ['-month']

    def __str__(self) -> str:
        return f'{self.month:%Y-%m} ({self.amount})'
