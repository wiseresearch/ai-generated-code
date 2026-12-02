"""
Unit tests for dashboard application
"""
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from .models import ServerUser, SystemLog


class LoginViewTest(TestCase):
    """Test cases for login functionality"""

    def setUp(self):
        """Set up test client and create test user"""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_login_page_loads(self):
        """Test that login page loads successfully"""
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'login.html')

    def test_valid_login(self):
        """Test successful login"""
        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'testpass123'
        }, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_invalid_login(self):
        """Test failed login with wrong credentials"""
        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'wrongpassword'
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)


class DashboardViewTest(TestCase):
    """Test cases for dashboard views"""

    def setUp(self):
        """Set up test client and create test user"""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.login(username='testuser', password='testpass123')

    def test_dashboard_requires_login(self):
        """Test that dashboard requires login"""
        self.client.logout()
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 302)  # Redirect to login

    def test_dashboard_loads_for_authenticated_user(self):
        """Test that dashboard loads for authenticated user"""
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'dashboard.html')


class UserListViewTest(TestCase):
    """Test cases for user list view"""

    def setUp(self):
        """Set up test client and create test users"""
        self.client = Client()
        self.admin = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='adminpass123'
        )
        self.client.login(username='admin', password='adminpass123')

        # Create test users
        for i in range(5):
            User.objects.create_user(
                username=f'user{i}',
                email=f'user{i}@example.com',
                password='testpass123'
            )

    def test_users_list_page_loads(self):
        """Test that users list page loads"""
        response = self.client.get(reverse('users_list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'users_list.html')

    def test_users_list_contains_users(self):
        """Test that users list contains users"""
        response = self.client.get(reverse('users_list'))
        self.assertContains(response, 'user0')


class NetworkDiagnosticTest(TestCase):
    """Test cases for network diagnostic view"""

    def setUp(self):
        """Set up test client and authentication"""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.login(username='testuser', password='testpass123')

    def test_network_diagnostic_page_loads(self):
        """Test that network diagnostic page loads"""
        response = self.client.get(reverse('network_diagnostic'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'network_diagnostic.html')


class SystemLogsViewTest(TestCase):
    """Test cases for system logs view"""

    def setUp(self):
        """Set up test client and create test logs"""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.login(username='testuser', password='testpass123')

        # Create test logs
        SystemLog.objects.create(
            level='ERROR',
            component='TestComponent',
            message='Test error message'
        )

    def test_system_logs_page_loads(self):
        """Test that system logs page loads"""
        response = self.client.get(reverse('system_logs'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'system_logs.html')

    def test_system_logs_contains_logs(self):
        """Test that system logs page contains logs"""
        response = self.client.get(reverse('system_logs'))
        self.assertContains(response, 'TestComponent')


class ServerUserModelTest(TestCase):
    """Test cases for ServerUser model"""

    def setUp(self):
        """Set up test data"""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_create_server_user(self):
        """Test creating a ServerUser"""
        server_user = ServerUser.objects.create(
            user=self.user,
            department='IT',
            is_active=True
        )
        self.assertEqual(server_user.user, self.user)
        self.assertEqual(server_user.department, 'IT')
        self.assertTrue(server_user.is_active)

    def test_server_user_string_representation(self):
        """Test ServerUser string representation"""
        server_user = ServerUser.objects.create(
            user=self.user,
            department='IT'
        )
        self.assertEqual(str(server_user), 'testuser')
