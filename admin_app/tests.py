from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from orders.models import Order


class AdminAppSecurityAndOrderTests(TestCase):

    def setUp(self):
        self.admin_username = 'testadmin'
        self.admin_password = 'AdminPassword123'
        self.admin_user = User.objects.create_superuser(
            username=self.admin_username,
            email='admin@gmail.com',
            password=self.admin_password,
        )
        self.customer = User.objects.create_user(
            username='student@gmail.com',
            email='student@gmail.com',
            password='StudentPass123',
            first_name='Student',
        )
        self.login_url = reverse('admin_login')
        self.dashboard_url = reverse('admin_dashboard')
        self.orders_url = reverse('admin_orders')

    def test_admin_login_blocks_external_redirect(self):
        response = self.client.post(
            f'{self.login_url}?next=https://evil.com',
            {'admin_id': self.admin_username, 'password': self.admin_password},
        )
        self.assertRedirects(response, self.dashboard_url)

    def test_admin_login_blocks_protocol_relative_redirect(self):
        response = self.client.post(
            f'{self.login_url}?next=//evil.com',
            {'admin_id': self.admin_username, 'password': self.admin_password},
        )
        self.assertRedirects(response, self.dashboard_url)

    def test_admin_login_allows_safe_internal_redirect(self):
        response = self.client.post(
            f'{self.login_url}?next={self.orders_url}',
            {'admin_id': self.admin_username, 'password': self.admin_password},
        )
        self.assertRedirects(response, self.orders_url)

    def test_admin_can_delete_order(self):
        order = Order.objects.create(
            customer=self.customer,
            order_number='ORD-TESTDEL',
            title='Sample Assignment',
            quantity=1,
            total_amount='500.00',
        )
        self.client.force_login(self.admin_user)
        response = self.client.post(
            self.orders_url,
            {'action': 'delete', 'order_id': order.pk},
        )
        self.assertRedirects(response, self.orders_url)
        self.assertFalse(Order.objects.filter(pk=order.pk).exists())
