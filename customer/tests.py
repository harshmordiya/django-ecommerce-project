
from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse


class CustomerLoginTests(TestCase):

    def setUp(self):
        self.email = "testuser@gmail.com"
        self.password = "Test@12345"

        self.user = User.objects.create_user(
            username=self.email,
            email=self.email,
            password=self.password,
            first_name="Test"
        )

        self.login_url = reverse("customer_login")

    def test_login_page_loads(self):
        response = self.client.get(self.login_url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "customer/login.html")

    def test_valid_customer_login(self):
        response = self.client.post(
            self.login_url,
            {
                "email": self.email,
                "password": self.password,
            }
        )

        self.assertRedirects(response, reverse("home"))
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_invalid_customer_login(self):
        response = self.client.post(
            self.login_url,
            {
                "email": self.email,
                "password": "WrongPass123",
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_external_redirect_is_blocked(self):
        response = self.client.post(
            f"{self.login_url}?next=https://google.com",
            {
                "email": self.email,
                "password": self.password,
            }
        )

        self.assertRedirects(response, reverse("home"))
        self.assertNotEqual(response.url, "https://google.com")

    def test_protocol_relative_redirect_is_blocked(self):
        response = self.client.post(
            f"{self.login_url}?next=//example.com",
            {
                "email": self.email,
                "password": self.password,
            }
        )

        self.assertRedirects(response, reverse("home"))
        self.assertNotEqual(response.url, "//example.com")

    def test_safe_internal_redirect(self):
        response = self.client.post(
            f"{self.login_url}?next=/about/",
            {
                "email": self.email,
                "password": self.password,
            }
        )

        self.assertRedirects(response, "/about/")
