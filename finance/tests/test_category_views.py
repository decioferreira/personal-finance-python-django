import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from finance.models import Category

User = get_user_model()


@pytest.fixture
def user(db):
    return User.objects.create_user(username='alice', password='testpass123')


@pytest.fixture
def other_user(db):
    return User.objects.create_user(username='bob', password='testpass123')


@pytest.mark.django_db
class TestCategoryListView:
    def test_requires_login(self, client):
        response = client.get(reverse('category-list'))

        assert response.status_code == 302
        assert response.url.startswith(reverse('login'))

    def test_shows_current_users_categories(self, client, user):
        Category.objects.create(user=user, name='Food')
        Category.objects.create(user=user, name='Transport')
        client.login(username='alice', password='testpass123')

        response = client.get(reverse('category-list'))

        names = {category.name for category in response.context['categories']}
        assert names == {'Food', 'Transport'}

    def test_does_not_show_other_users_categories(self, client, user, other_user):
        Category.objects.create(user=user, name='Food')
        Category.objects.create(user=other_user, name='Secret')
        client.login(username='alice', password='testpass123')

        response = client.get(reverse('category-list'))

        names = {category.name for category in response.context['categories']}
        assert names == {'Food'}
