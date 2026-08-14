"""Monthly aggregation queries: spending totals, category breakdowns,
income, and the remaining balance for a given user and month.

This is the "service/query layer" called for in the project spec once
calculations need more than a single ORM call - views and templates
should call these functions rather than aggregating data themselves.
"""

import calendar
import datetime
from decimal import Decimal

from django.db.models import QuerySet, Sum

from finance.models import MonthlyIncome, SpendingEntry

ZERO = Decimal('0.00')


def _month_date_range(month: datetime.date) -> tuple[datetime.date, datetime.date]:
    """Returns a half-open [start, end) range covering the given month.

    Filtering with date__gte/date__lt on this range (rather than
    date__year=/date__month=) lets the database use an index on `date`
    directly, instead of computing YEAR()/MONTH() per row.
    """
    start = month.replace(day=1)
    days_in_month = calendar.monthrange(start.year, start.month)[1]
    end = start + datetime.timedelta(days=days_in_month)
    return start, end


def _spending_queryset_for_month(user, month: datetime.date) -> QuerySet[SpendingEntry]:
    start, end = _month_date_range(month)
    return SpendingEntry.objects.filter(user=user, date__gte=start, date__lt=end)


def total_spending_for_month(user, month: datetime.date) -> Decimal:
    total = _spending_queryset_for_month(user, month).aggregate(total=Sum('amount'))['total']
    return total if total is not None else ZERO


def spending_by_category_for_month(user, month: datetime.date) -> QuerySet:
    """Returns rows of {'category__name': str, 'total': Decimal}, largest first."""
    return (
        _spending_queryset_for_month(user, month)
        .values('category__name')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )


def income_for_month(user, month: datetime.date) -> Decimal:
    income = MonthlyIncome.objects.filter(user=user, month=month.replace(day=1)).first()
    return income.amount if income is not None else ZERO


def remaining_for_month(user, month: datetime.date) -> Decimal:
    return income_for_month(user, month) - total_spending_for_month(user, month)
