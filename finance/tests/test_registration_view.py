import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

User = get_user_model()


@pytest.mark.django_db
class TestRegistrationView:
    def test_registration_page_loads(self, client):
        response = client.get(reverse('register'))

        assert response.status_code == 200
        assert 'form' in response.context

    def test_valid_registration_creates_user(self, client):
        client.post(
            reverse('register'),
            {
                'username': 'alice',
                'password1': 'a-strong-password-123',
                'password2': 'a-strong-password-123',
            },
        )

        assert User.objects.filter(username='alice').exists()

    def test_valid_registration_logs_user_in_and_redirects(self, client):
        response = client.post(
            reverse('register'),
            {
                'username': 'alice',
                'password1': 'a-strong-password-123',
                'password2': 'a-strong-password-123',
            },
        )

        assert response.status_code == 302
        assert response.wsgi_request.user.is_anonymous is False

    def test_registration_with_mismatched_passwords_does_not_create_user(self, client):
        response = client.post(
            reverse('register'),
            {
                'username': 'alice',
                'password1': 'a-strong-password-123',
                'password2': 'a-different-password-456',
            },
        )

        assert response.status_code == 200
        assert not User.objects.filter(username='alice').exists()

    def test_registration_with_duplicate_username_does_not_create_second_user(self, client):
        User.objects.create_user(username='alice', password='existing-password-123')

        response = client.post(
            reverse('register'),
            {
                'username': 'alice',
                'password1': 'a-strong-password-123',
                'password2': 'a-strong-password-123',
            },
        )

        assert response.status_code == 200
        assert User.objects.filter(username='alice').count() == 1
