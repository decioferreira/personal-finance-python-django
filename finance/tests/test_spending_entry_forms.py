import datetime
from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model

from finance.forms import SpendingEntryForm
from finance.models import Category

User = get_user_model()


@pytest.fixture
def user(db):
    return User.objects.create_user(username='alice', password='testpass123')


@pytest.fixture
def category(user):
    return Category.objects.create(user=user, name='Food')


def valid_data(category):
    return {
        'date': '2026-08-14',
        'amount': '23.50',
        'description': 'Lunch',
        'category': category.pk,
    }


@pytest.mark.django_db
class TestSpendingEntryForm:
    def test_valid_data_is_accepted(self, user, category):
        form = SpendingEntryForm(user=user, data=valid_data(category))

        assert form.is_valid()

    def test_negative_amount_is_rejected(self, user, category):
        # The positive-amount rule lives in the model's CheckConstraint
        # (see finance.models.SpendingEntry), which full_clean() surfaces
        # as a non-field error rather than one attached to 'amount'.
        data = valid_data(category) | {'amount': '-5.00'}

        form = SpendingEntryForm(user=user, data=data)

        assert not form.is_valid()
        assert form.non_field_errors()

    def test_zero_amount_is_rejected(self, user, category):
        data = valid_data(category) | {'amount': '0.00'}

        form = SpendingEntryForm(user=user, data=data)

        assert not form.is_valid()
        assert form.non_field_errors()

    def test_missing_date_is_rejected(self, user, category):
        data = valid_data(category) | {'date': ''}

        form = SpendingEntryForm(user=user, data=data)

        assert not form.is_valid()
        assert 'date' in form.errors

    def test_missing_description_is_rejected(self, user, category):
        data = valid_data(category) | {'description': ''}

        form = SpendingEntryForm(user=user, data=data)

        assert not form.is_valid()
        assert 'description' in form.errors

    def test_invalid_date_is_rejected(self, user, category):
        data = valid_data(category) | {'date': 'not-a-date'}

        form = SpendingEntryForm(user=user, data=data)

        assert not form.is_valid()
        assert 'date' in form.errors

    def test_category_field_only_lists_current_users_categories(self, user, category):
        other_user = User.objects.create_user(username='bob', password='testpass123')
        other_category = Category.objects.create(user=other_user, name='Secret')

        form = SpendingEntryForm(user=user)

        category_ids = {c.pk for c in form.fields['category'].queryset}
        assert category_ids == {category.pk}
        assert other_category.pk not in category_ids

    def test_cannot_submit_another_users_category(self, user, category):
        other_user = User.objects.create_user(username='bob', password='testpass123')
        other_category = Category.objects.create(user=other_user, name='Secret')
        data = valid_data(category) | {'category': other_category.pk}

        form = SpendingEntryForm(user=user, data=data)

        assert not form.is_valid()
        assert 'category' in form.errors

    def test_save_assigns_current_user(self, user, category):
        form = SpendingEntryForm(user=user, data=valid_data(category))
        form.is_valid()

        entry = form.save()

        assert entry.user == user
        assert entry.date == datetime.date(2026, 8, 14)
        assert entry.amount == Decimal('23.50')
