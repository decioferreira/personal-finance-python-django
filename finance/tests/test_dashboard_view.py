import datetime
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from finance.models import Category, MonthlyIncome, SpendingEntry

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


def dashboard_url(year, month):
    return reverse('dashboard-month', args=[year, month])


@pytest.mark.django_db
class TestDashboardCurrentMonthRedirect:
    def test_requires_login(self, client):
        response = client.get(reverse('dashboard'))

        assert response.status_code == 302
        assert response.url.startswith(reverse('login'))

    def test_redirects_to_current_month(self, client, user):
        client.login(username='alice', password='testpass123')

        with patch('finance.views.timezone.localdate', return_value=datetime.date(2026, 8, 14)):
            response = client.get(reverse('dashboard'))

        assert response.status_code == 302
        assert response.url == dashboard_url(2026, 8)


@pytest.mark.django_db
class TestDashboardView:
    def test_requires_login(self, client):
        response = client.get(dashboard_url(2026, 8))

        assert response.status_code == 302
        assert response.url.startswith(reverse('login'))

    def test_invalid_month_returns_404(self, client, user):
        client.login(username='alice', password='testpass123')

        response = client.get(dashboard_url(2026, 13))

        assert response.status_code == 404

    def test_shows_correct_month(self, client, user):
        client.login(username='alice', password='testpass123')

        response = client.get(dashboard_url(2026, 8))

        assert response.context['month_date'] == datetime.date(2026, 8, 1)

    def test_shows_income_spending_and_remaining(self, client, user, food):
        MonthlyIncome.objects.create(
            user=user, month=datetime.date(2026, 8, 1), amount=Decimal('2500.00')
        )
        SpendingEntry.objects.create(
            user=user,
            category=food,
            date=datetime.date(2026, 8, 5),
            amount=Decimal('735.70'),
            description='Groceries',
        )
        client.login(username='alice', password='testpass123')

        response = client.get(dashboard_url(2026, 8))

        assert response.context['income'] == Decimal('2500.00')
        assert response.context['total_spending'] == Decimal('735.70')
        assert response.context['remaining'] == Decimal('1764.30')

    def test_shows_category_totals(self, client, user, food):
        transport = Category.objects.create(user=user, name='Transport')
        SpendingEntry.objects.create(
            user=user,
            category=food,
            date=datetime.date(2026, 8, 5),
            amount=Decimal('20.00'),
            description='a',
        )
        SpendingEntry.objects.create(
            user=user,
            category=transport,
            date=datetime.date(2026, 8, 6),
            amount=Decimal('10.00'),
            description='b',
        )
        client.login(username='alice', password='testpass123')

        response = client.get(dashboard_url(2026, 8))

        totals = {
            row['category__name']: row['total'] for row in response.context['category_totals']
        }
        assert totals == {'Food': Decimal('20.00'), 'Transport': Decimal('10.00')}

    def test_does_not_show_other_users_data(self, client, user, other_user):
        other_category = Category.objects.create(user=other_user, name='Secret')
        SpendingEntry.objects.create(
            user=other_user,
            category=other_category,
            date=datetime.date(2026, 8, 5),
            amount=Decimal('999.00'),
            description='hidden',
        )
        MonthlyIncome.objects.create(
            user=other_user, month=datetime.date(2026, 8, 1), amount=Decimal('5000.00')
        )
        client.login(username='alice', password='testpass123')

        response = client.get(dashboard_url(2026, 8))

        assert response.context['income'] == Decimal('0.00')
        assert response.context['total_spending'] == Decimal('0.00')
        assert list(response.context['category_totals']) == []

    def test_provides_previous_and_next_month_links(self, client, user):
        client.login(username='alice', password='testpass123')

        response = client.get(dashboard_url(2026, 8))

        assert response.context['previous_month'] == datetime.date(2026, 7, 1)
        assert response.context['next_month'] == datetime.date(2026, 9, 1)

    def test_previous_month_link_crosses_year_boundary(self, client, user):
        client.login(username='alice', password='testpass123')

        response = client.get(dashboard_url(2026, 1))

        assert response.context['previous_month'] == datetime.date(2025, 12, 1)
        assert response.context['next_month'] == datetime.date(2026, 2, 1)
