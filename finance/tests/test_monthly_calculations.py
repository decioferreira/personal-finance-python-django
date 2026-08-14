import datetime
from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model

from finance.models import Category, MonthlyIncome, SpendingEntry
from finance.services import (
    income_for_month,
    remaining_for_month,
    spending_by_category_for_month,
    total_spending_for_month,
)

User = get_user_model()


@pytest.fixture
def user(db):
    return User.objects.create_user(username='alice', password='testpass123')


@pytest.fixture
def other_user(db):
    return User.objects.create_user(username='bob', password='testpass123')


@pytest.fixture
def food(user):
    return Category.objects.create(user=user, name='Food')


@pytest.fixture
def transport(user):
    return Category.objects.create(user=user, name='Transport')


def spend(user, category, date, amount, description='entry'):
    return SpendingEntry.objects.create(
        user=user, category=category, date=date, amount=Decimal(amount), description=description
    )


AUGUST = datetime.date(2026, 8, 1)


@pytest.mark.django_db
class TestTotalSpendingForMonth:
    def test_no_spending_returns_zero(self, user):
        assert total_spending_for_month(user, AUGUST) == Decimal('0.00')

    def test_sums_entries_within_the_month(self, user, food, transport):
        spend(user, food, datetime.date(2026, 8, 5), '20.00')
        spend(user, transport, datetime.date(2026, 8, 10), '15.50')

        assert total_spending_for_month(user, AUGUST) == Decimal('35.50')

    def test_excludes_entries_from_adjacent_months(self, user, food):
        spend(user, food, datetime.date(2026, 7, 31), '100.00')
        spend(user, food, datetime.date(2026, 9, 1), '100.00')
        spend(user, food, datetime.date(2026, 8, 15), '20.00')

        assert total_spending_for_month(user, AUGUST) == Decimal('20.00')

    def test_includes_entry_on_first_day_of_month(self, user, food):
        spend(user, food, datetime.date(2026, 8, 1), '10.00')

        assert total_spending_for_month(user, AUGUST) == Decimal('10.00')

    def test_includes_entry_on_last_day_of_month(self, user, food):
        spend(user, food, datetime.date(2026, 8, 31), '10.00')

        assert total_spending_for_month(user, AUGUST) == Decimal('10.00')

    def test_excludes_other_users_entries(self, user, other_user, food):
        other_category = Category.objects.create(user=other_user, name='Food')
        spend(other_user, other_category, datetime.date(2026, 8, 5), '999.00')
        spend(user, food, datetime.date(2026, 8, 5), '20.00')

        assert total_spending_for_month(user, AUGUST) == Decimal('20.00')


@pytest.mark.django_db
class TestSpendingByCategoryForMonth:
    def test_no_spending_returns_empty(self, user):
        assert list(spending_by_category_for_month(user, AUGUST)) == []

    def test_groups_and_sums_by_category(self, user, food, transport):
        spend(user, food, datetime.date(2026, 8, 5), '20.00')
        spend(user, food, datetime.date(2026, 8, 6), '10.00')
        spend(user, transport, datetime.date(2026, 8, 10), '15.50')

        rows = spending_by_category_for_month(user, AUGUST)
        totals = {row['category__name']: row['total'] for row in rows}

        assert totals == {'Food': Decimal('30.00'), 'Transport': Decimal('15.50')}

    def test_excludes_entries_from_other_months(self, user, food):
        spend(user, food, datetime.date(2026, 7, 15), '50.00')
        spend(user, food, datetime.date(2026, 8, 15), '20.00')

        rows = spending_by_category_for_month(user, AUGUST)
        totals = {row['category__name']: row['total'] for row in rows}

        assert totals == {'Food': Decimal('20.00')}


@pytest.mark.django_db
class TestIncomeForMonth:
    def test_no_income_record_returns_zero(self, user):
        assert income_for_month(user, AUGUST) == Decimal('0.00')

    def test_returns_recorded_income(self, user):
        MonthlyIncome.objects.create(user=user, month=AUGUST, amount=Decimal('2500.00'))

        assert income_for_month(user, AUGUST) == Decimal('2500.00')

    def test_does_not_return_other_users_income(self, user, other_user):
        MonthlyIncome.objects.create(user=other_user, month=AUGUST, amount=Decimal('9999.00'))

        assert income_for_month(user, AUGUST) == Decimal('0.00')

    def test_does_not_return_income_from_another_month(self, user):
        MonthlyIncome.objects.create(
            user=user, month=datetime.date(2026, 7, 1), amount=Decimal('1000.00')
        )

        assert income_for_month(user, AUGUST) == Decimal('0.00')


@pytest.mark.django_db
class TestRemainingForMonth:
    def test_no_income_no_spending_is_zero(self, user):
        assert remaining_for_month(user, AUGUST) == Decimal('0.00')

    def test_income_but_no_spending_equals_income(self, user):
        MonthlyIncome.objects.create(user=user, month=AUGUST, amount=Decimal('2500.00'))

        assert remaining_for_month(user, AUGUST) == Decimal('2500.00')

    def test_no_income_with_spending_is_negative(self, user, food):
        spend(user, food, datetime.date(2026, 8, 5), '50.00')

        assert remaining_for_month(user, AUGUST) == Decimal('-50.00')

    def test_income_minus_spending(self, user, food):
        MonthlyIncome.objects.create(user=user, month=AUGUST, amount=Decimal('2500.00'))
        spend(user, food, datetime.date(2026, 8, 5), '735.70')

        assert remaining_for_month(user, AUGUST) == Decimal('1764.30')

    def test_spending_greater_than_income_is_negative(self, user, food):
        MonthlyIncome.objects.create(user=user, month=AUGUST, amount=Decimal('100.00'))
        spend(user, food, datetime.date(2026, 8, 5), '150.00')

        assert remaining_for_month(user, AUGUST) == Decimal('-50.00')
