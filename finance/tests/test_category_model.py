import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction

from finance.models import Category

User = get_user_model()


@pytest.fixture
def user(db):
    return User.objects.create_user(username='alice', password='testpass123')


@pytest.mark.django_db
class TestCategoryModel:
    def test_category_can_be_created_with_user_and_name(self, user):
        category = Category.objects.create(user=user, name='Food')

        assert category.user == user
        assert category.name == 'Food'

    def test_category_str_returns_name(self, user):
        category = Category.objects.create(user=user, name='Food')

        assert str(category) == 'Food'

    def test_category_has_created_at_and_updated_at_timestamps(self, user):
        category = Category.objects.create(user=user, name='Food')

        assert category.created_at is not None
        assert category.updated_at is not None

    def test_category_name_must_be_unique_per_user(self, user):
        Category.objects.create(user=user, name='Food')

        with pytest.raises(IntegrityError), transaction.atomic():
            Category.objects.create(user=user, name='Food')

    def test_same_category_name_allowed_for_different_users(self, user):
        other_user = User.objects.create_user(username='bob', password='testpass123')
        Category.objects.create(user=user, name='Food')

        other_users_category = Category.objects.create(user=other_user, name='Food')

        assert other_users_category.name == 'Food'
