import datetime
from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction

from finance.models import MonthlyIncome

User = get_user_model()


@pytest.fixture
def user(db):
    return User.objects.create_user(username='alice', password='testpass123')


@pytest.mark.django_db
class TestMonthlyIncomeModel:
    def test_monthly_income_can_be_created(self, user):
        income = MonthlyIncome.objects.create(
            user=user,
            month=datetime.date(2026, 8, 1),
            amount=Decimal('2500.00'),
        )

        assert income.user == user
        assert income.month == datetime.date(2026, 8, 1)
        assert income.amount == Decimal('2500.00')

    def test_amount_is_stored_as_decimal_not_float(self, user):
        income = MonthlyIncome.objects.create(
            user=user,
            month=datetime.date(2026, 8, 1),
            amount=Decimal('2500.55'),
        )
        income.refresh_from_db()

        assert isinstance(income.amount, Decimal)
        assert income.amount == Decimal('2500.55')

    def test_str_representation_includes_month_and_amount(self, user):
        income = MonthlyIncome.objects.create(
            user=user,
            month=datetime.date(2026, 8, 1),
            amount=Decimal('2500.00'),
        )

        assert '2026-08' in str(income)
        assert '2500.00' in str(income)

    def test_created_at_and_updated_at_set_automatically(self, user):
        income = MonthlyIncome.objects.create(
            user=user,
            month=datetime.date(2026, 8, 1),
            amount=Decimal('2500.00'),
        )

        assert income.created_at is not None
        assert income.updated_at is not None

    def test_only_one_income_record_per_user_per_month(self, user):
        MonthlyIncome.objects.create(
            user=user,
            month=datetime.date(2026, 8, 1),
            amount=Decimal('2500.00'),
        )

        with pytest.raises(IntegrityError), transaction.atomic():
            MonthlyIncome.objects.create(
                user=user,
                month=datetime.date(2026, 8, 1),
                amount=Decimal('3000.00'),
            )

    def test_same_month_allowed_for_different_users(self, user):
        other_user = User.objects.create_user(username='bob', password='testpass123')
        MonthlyIncome.objects.create(
            user=user,
            month=datetime.date(2026, 8, 1),
            amount=Decimal('2500.00'),
        )

        other_income = MonthlyIncome.objects.create(
            user=other_user,
            month=datetime.date(2026, 8, 1),
            amount=Decimal('1800.00'),
        )

        assert other_income.month == datetime.date(2026, 8, 1)

    def test_negative_amount_is_rejected_at_database_level(self, user):
        with pytest.raises(IntegrityError), transaction.atomic():
            MonthlyIncome.objects.create(
                user=user,
                month=datetime.date(2026, 8, 1),
                amount=Decimal('-100.00'),
            )

    def test_month_must_be_the_first_day_of_the_month(self, user):
        with pytest.raises(IntegrityError), transaction.atomic():
            MonthlyIncome.objects.create(
                user=user,
                month=datetime.date(2026, 8, 15),
                amount=Decimal('2500.00'),
            )
