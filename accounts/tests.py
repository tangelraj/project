from django.urls import reverse
from rest_framework.test import APITestCase, APIClient, override_settings
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.authtoken.models import Token
from .models import Profile
from rest_framework.throttling import UserRateThrottle
from django.core.cache import cache

User = get_user_model()

class AccountsTestCase(APITestCase):
    def setUp(self):
        self.register_url = reverse('register')
        self.login_url = reverse('login')
        # create a user via ORM
        cache.clear()
        self.user = User.objects.create_user(username='alice', password='password123', email='a@example.com')
        self.token, _ = Token.objects.get_or_create(user=self.user)
        UserRateThrottle.cache.clear()

    def test_unauthorized_access_profile(self):
        # try to get profiles v1 without auth -> 401
        res = self.client.get('/api/v1/profiles/')
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_register_and_login(self):
        # register new user
        res = self.client.post('/api/auth/register/', {'username': 'bob', 'email': 'b@example.com', 'password': 'secret123'})
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        # login registered user
        res2 = self.client.post('/api/auth/login/', {'username': 'bob', 'password': 'secret123'})
        self.assertEqual(res2.status_code, status.HTTP_200_OK)
        self.assertIn('token', res2.data)

    def test_versioned_endpoints_v1_v2(self):
        # authenticate as alice
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)
        # v1 profile list should show v1 fields
        res_v1 = client.get('/api/v1/profiles/')
        self.assertEqual(res_v1.status_code, status.HTTP_200_OK)
        # result entries should not contain 'preferences' (v1)
        if res_v1.data:  # if list not empty
            first = res_v1.data[0]
            self.assertNotIn('preferences', first)
        # v2 profile list should include 'preferences'
        res_v2 = client.get('/api/v2/profiles/')
        self.assertEqual(res_v2.status_code, status.HTTP_200_OK)
        if res_v2.data:
            first2 = res_v2.data[0]
            self.assertIn('preferences', first2)

    @override_settings(REST_FRAMEWORK={'DEFAULT_THROTTLE_RATES': {'user': '2/min'}})
    def test_user_rate_throttle_exceed(self):
        url = reverse("profile-detail", kwargs={"pk": self.user.profile.id})
        r1 = self.client.get(url)
        r2 = self.client.get(url)
        r3 = self.client.get(url)  # should hit limit

        self.assertEqual(r1.status_code, status.HTTP_200_OK)
        self.assertEqual(r2.status_code, status.HTTP_200_OK)
        self.assertEqual(r3.status_code, status.HTTP_429_TOO_MANY_REQUESTS)
