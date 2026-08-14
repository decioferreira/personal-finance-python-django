import pytest
from django.contrib.auth import get_user_model

from finance.forms import CategoryForm
from finance.models import Category

User = get_user_model()


@pytest.fixture
def user(db):
    return User.objects.create_user(username='alice', password='testpass123')


@pytest.mark.django_db
class TestCategoryForm:
    def test_valid_data_is_accepted(self, user):
        form = CategoryForm(user=user, data={'name': 'Food'})

        assert form.is_valid()

    def test_empty_name_is_rejected(self, user):
        form = CategoryForm(user=user, data={'name': ''})

        assert not form.is_valid()
        assert 'name' in form.errors

    def test_duplicate_name_for_same_user_is_rejected(self, user):
        Category.objects.create(user=user, name='Food')

        form = CategoryForm(user=user, data={'name': 'Food'})

        assert not form.is_valid()
        assert 'name' in form.errors

    def test_same_name_allowed_for_different_user(self, user):
        other_user = User.objects.create_user(username='bob', password='testpass123')
        Category.objects.create(user=other_user, name='Food')

        form = CategoryForm(user=user, data={'name': 'Food'})

        assert form.is_valid()

    def test_save_assigns_the_given_user(self, user):
        form = CategoryForm(user=user, data={'name': 'Food'})
        form.is_valid()

        category = form.save()

        assert category.user == user
