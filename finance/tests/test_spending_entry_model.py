import datetime
from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError

from finance.models import Category, SpendingEntry

User = get_user_model()


@pytest.fixture
def user(db):
    return User.objects.create_user(username='alice', password='testpass123')


@pytest.fixture
def category(user):
    return Category.objects.create(user=user, name='Food')


@pytest.mark.django_db
class TestSpendingEntryModel:
    def test_spending_entry_can_be_created_with_all_fields(self, user, category):
        entry = SpendingEntry.objects.create(
            user=user,
            date=datetime.date(2026, 8, 14),
            amount=Decimal('23.50'),
            description='Lunch',
            category=category,
        )

        assert entry.user == user
        assert entry.date == datetime.date(2026, 8, 14)
        assert entry.amount == Decimal('23.50')
        assert entry.description == 'Lunch'
        assert entry.category == category

    def test_amount_is_stored_as_decimal_not_float(self, user, category):
        entry = SpendingEntry.objects.create(
            user=user,
            date=datetime.date(2026, 8, 14),
            amount=Decimal('19.99'),
            description='Coffee',
            category=category,
        )
        entry.refresh_from_db()

        assert isinstance(entry.amount, Decimal)
        assert entry.amount == Decimal('19.99')

    def test_str_representation_includes_description_and_amount(self, user, category):
        entry = SpendingEntry.objects.create(
            user=user,
            date=datetime.date(2026, 8, 14),
            amount=Decimal('23.50'),
            description='Lunch',
            category=category,
        )

        assert 'Lunch' in str(entry)
        assert '23.50' in str(entry)

    def test_created_at_and_updated_at_set_automatically(self, user, category):
        entry = SpendingEntry.objects.create(
            user=user,
            date=datetime.date(2026, 8, 14),
            amount=Decimal('23.50'),
            description='Lunch',
            category=category,
        )

        assert entry.created_at is not None
        assert entry.updated_at is not None

    def test_negative_amount_is_rejected_at_database_level(self, user, category):
        with pytest.raises(IntegrityError), transaction.atomic():
            SpendingEntry.objects.create(
                user=user,
                date=datetime.date(2026, 8, 14),
                amount=Decimal('-5.00'),
                description='Refund?',
                category=category,
            )

    def test_zero_amount_is_rejected_at_database_level(self, user, category):
        with pytest.raises(IntegrityError), transaction.atomic():
            SpendingEntry.objects.create(
                user=user,
                date=datetime.date(2026, 8, 14),
                amount=Decimal('0.00'),
                description='Nothing',
                category=category,
            )

    def test_category_is_required(self, user):
        with pytest.raises(IntegrityError), transaction.atomic():
            SpendingEntry.objects.create(
                user=user,
                date=datetime.date(2026, 8, 14),
                amount=Decimal('10.00'),
                description='Mystery',
                category=None,
            )

    def test_full_clean_rejects_non_positive_amount(self, user, category):
        entry = SpendingEntry(
            user=user,
            date=datetime.date(2026, 8, 14),
            amount=Decimal('0.00'),
            description='Nothing',
            category=category,
        )

        with pytest.raises(ValidationError):
            entry.full_clean()

    def test_deleting_category_with_entries_is_protected(self, user, category):
        SpendingEntry.objects.create(
            user=user,
            date=datetime.date(2026, 8, 14),
            amount=Decimal('10.00'),
            description='Lunch',
            category=category,
        )

        with pytest.raises(ProtectedError):
            category.delete()
