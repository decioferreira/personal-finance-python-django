import datetime
from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from finance.models import Category, SpendingEntry

User = get_user_model()


@pytest.fixture
def user(db):
    return User.objects.create_user(username='alice', password='testpass123')


@pytest.fixture
def other_user(db):
    return User.objects.create_user(username='bob', password='testpass123')


@pytest.fixture
def category(user):
    return Category.objects.create(user=user, name='Food')


@pytest.fixture
def other_category(other_user):
    return Category.objects.create(user=other_user, name='Secret')


def make_entry(user, category, **overrides):
    defaults = {
        'user': user,
        'date': datetime.date(2026, 8, 14),
        'amount': Decimal('23.50'),
        'description': 'Lunch',
        'category': category,
    }
    return SpendingEntry.objects.create(**(defaults | overrides))


@pytest.mark.django_db
class TestSpendingEntryListView:
    def test_requires_login(self, client):
        response = client.get(reverse('spending-entry-list'))

        assert response.status_code == 302
        assert response.url.startswith(reverse('login'))

    def test_shows_only_current_users_entries(
        self, client, user, category, other_user, other_category
    ):
        make_entry(user, category, description='Lunch')
        make_entry(other_user, other_category, description='Secret purchase')
        client.login(username='alice', password='testpass123')

        response = client.get(reverse('spending-entry-list'))

        descriptions = {e.description for e in response.context['spending_entries']}
        assert descriptions == {'Lunch'}


@pytest.mark.django_db
class TestSpendingEntryCreateView:
    def test_requires_login(self, client):
        response = client.get(reverse('spending-entry-create'))

        assert response.status_code == 302
        assert response.url.startswith(reverse('login'))

    def test_valid_post_creates_entry_for_current_user(self, client, user, category):
        client.login(username='alice', password='testpass123')

        client.post(
            reverse('spending-entry-create'),
            {
                'date': '2026-08-14',
                'amount': '23.50',
                'description': 'Lunch',
                'category': category.pk,
            },
        )

        entry = SpendingEntry.objects.get(description='Lunch')
        assert entry.user == user

    def test_valid_post_redirects_to_list(self, client, user, category):
        client.login(username='alice', password='testpass123')

        response = client.post(
            reverse('spending-entry-create'),
            {
                'date': '2026-08-14',
                'amount': '23.50',
                'description': 'Lunch',
                'category': category.pk,
            },
        )

        assert response.status_code == 302
        assert response.url == reverse('spending-entry-list')

    def test_cannot_assign_another_users_category(self, client, user, category, other_category):
        client.login(username='alice', password='testpass123')

        response = client.post(
            reverse('spending-entry-create'),
            {
                'date': '2026-08-14',
                'amount': '23.50',
                'description': 'Lunch',
                'category': other_category.pk,
            },
        )

        assert response.status_code == 200
        assert not SpendingEntry.objects.filter(description='Lunch').exists()


@pytest.mark.django_db
class TestSpendingEntryUpdateView:
    def test_requires_login(self, client, user, category):
        entry = make_entry(user, category)

        response = client.get(reverse('spending-entry-update', args=[entry.pk]))

        assert response.status_code == 302
        assert response.url.startswith(reverse('login'))

    def test_owner_can_update_entry(self, client, user, category):
        entry = make_entry(user, category)
        client.login(username='alice', password='testpass123')

        client.post(
            reverse('spending-entry-update', args=[entry.pk]),
            {
                'date': '2026-08-14',
                'amount': '30.00',
                'description': 'Dinner',
                'category': category.pk,
            },
        )

        entry.refresh_from_db()
        assert entry.description == 'Dinner'
        assert entry.amount == Decimal('30.00')

    def test_other_user_gets_404(self, client, user, category, other_user):
        entry = make_entry(user, category)
        client.login(username='bob', password='testpass123')

        response = client.get(reverse('spending-entry-update', args=[entry.pk]))

        assert response.status_code == 404


@pytest.mark.django_db
class TestSpendingEntryDeleteView:
    def test_requires_login(self, client, user, category):
        entry = make_entry(user, category)

        response = client.get(reverse('spending-entry-delete', args=[entry.pk]))

        assert response.status_code == 302
        assert response.url.startswith(reverse('login'))

    def test_owner_can_delete_entry(self, client, user, category):
        entry = make_entry(user, category)
        client.login(username='alice', password='testpass123')

        response = client.post(reverse('spending-entry-delete', args=[entry.pk]))

        assert response.status_code == 302
        assert not SpendingEntry.objects.filter(pk=entry.pk).exists()

    def test_other_user_gets_404(self, client, user, category, other_user):
        entry = make_entry(user, category)
        client.login(username='bob', password='testpass123')

        response = client.post(reverse('spending-entry-delete', args=[entry.pk]))

        assert response.status_code == 404
        assert SpendingEntry.objects.filter(pk=entry.pk).exists()
