from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class AccountPageTests(TestCase):
    def test_account_page_requires_login(self):
        response = self.client.get(reverse('account'))

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_logged_in_user_can_view_account_page(self):
        user = User.objects.create_user(username='accountuser', password='Password123!')
        self.client.login(username='accountuser', password='Password123!')

        response = self.client.get(reverse('account'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Account Info')
        self.assertContains(response, 'accountuser')
