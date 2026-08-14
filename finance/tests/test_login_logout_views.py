import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

User = get_user_model()


@pytest.fixture
def user(db):
    return User.objects.create_user(username='alice', password='testpass123')


@pytest.mark.django_db
class TestLoginView:
    def test_login_page_loads(self, client):
        response = client.get(reverse('login'))

        assert response.status_code == 200

    def test_valid_login_authenticates_user(self, client, user):
        response = client.post(
            reverse('login'),
            {'username': 'alice', 'password': 'testpass123'},
        )

        assert response.status_code == 302
        assert response.wsgi_request.user.is_anonymous is False

    def test_invalid_login_does_not_authenticate(self, client, user):
        response = client.post(
            reverse('login'),
            {'username': 'alice', 'password': 'wrong-password'},
        )

        assert response.status_code == 200
        assert response.context['user'].is_anonymous is True


@pytest.mark.django_db
class TestLogoutView:
    def test_logout_logs_user_out(self, client, user):
        client.login(username='alice', password='testpass123')

        client.post(reverse('logout'))

        response = client.get(reverse('login'))
        assert response.wsgi_request.user.is_anonymous is True
