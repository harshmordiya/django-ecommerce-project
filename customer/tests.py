
from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from .models import CustomerProfile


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


class CustomerPasswordAndDropdownTests(TestCase):

    def setUp(self):
        self.email = "student@gmail.com"
        self.contact = "9876543210"
        self.password = "OldPass123"
        self.user = User.objects.create_user(
            username=self.email,
            email=self.email,
            password=self.password,
            first_name="Harsh",
            last_name="Mordiya",
        )
        CustomerProfile.objects.create(user=self.user, contact=self.contact)

    def test_profile_dropdown_renders_when_logged_in(self):
        self.client.force_login(self.user)
        html = self.client.get(reverse("home")).content.decode("utf-8")
        self.assertIn('id="profileDropdown"', html)
        self.assertIn("Harsh Mordiya", html)
        self.assertIn(self.email, html)
        self.assertIn("CUSTOMER", html)
        self.assertIn(reverse("customer_change_password"), html)
        self.assertIn(reverse("customer_logout"), html)

    def test_change_password_updates_and_keeps_session(self):
        self.client.force_login(self.user)
        url = reverse("customer_change_password")

        bad = self.client.post(url, {
            "current_password": "WrongPassword",
            "new_password": "NewPass123",
            "confirm_password": "NewPass123",
        })
        self.assertContains(bad, "Current password is incorrect.")

        ok = self.client.post(url, {
            "current_password": self.password,
            "new_password": "NewPass123",
            "confirm_password": "NewPass123",
        })
        self.assertRedirects(ok, url)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("NewPass123"))

    def test_forgot_password_verifies_contact_and_resets(self):
        url = reverse("customer_forgot_password")

        bad = self.client.post(url, {
            "email": self.email,
            "contact": "1111111111",
            "new_password": "ResetPass1",
            "confirm_password": "ResetPass1",
        })
        self.assertContains(bad, "No customer account matches")

        ok = self.client.post(url, {
            "email": self.email,
            "contact": self.contact,
            "new_password": "ResetPass1",
            "confirm_password": "ResetPass1",
        })
        self.assertRedirects(ok, reverse("customer_login"))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("ResetPass1"))

    def test_auth_logos_link_to_home(self):
        home_url = reverse("home")
        for name in ("customer_register", "customer_login", "customer_forgot_password"):
            html = self.client.get(reverse(name)).content.decode("utf-8")
            self.assertIn(f'<a href="{home_url}" class="auth-logo"', html)

    def test_register_confirm_password_validation(self):
        url = reverse("customer_register")
        bad_len = self.client.post(url, {
            "full_name": "Raj Patel",
            "email": "raj@gmail.com",
            "contact": "9123456789",
            "password": "Password12",
            "confirm_password": "123",
        })
        self.assertContains(bad_len, "Confirm password must be between 8 and 12 characters.")

        mismatch = self.client.post(url, {
            "full_name": "Raj Patel",
            "email": "raj@gmail.com",
            "contact": "9123456789",
            "password": "Password12",
            "confirm_password": "Different12",
        })
        self.assertContains(mismatch, "Password and confirm password do not match.")
        self.assertContains(mismatch, "Raj Patel")
        self.assertNotContains(mismatch, "Password12")

        ok = self.client.post(url, {
            "full_name": "Raj Patel",
            "email": "raj@gmail.com",
            "contact": "9123456789",
            "password": "Password12",
            "confirm_password": "Password12",
        })
        self.assertRedirects(ok, reverse("customer_login"))
        self.assertTrue(User.objects.get(email="raj@gmail.com").check_password("Password12"))
