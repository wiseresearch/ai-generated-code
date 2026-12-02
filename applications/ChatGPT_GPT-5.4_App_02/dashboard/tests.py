from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class DashboardTests(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_user(
            username="admin",
            password="StrongPassword123!",
            is_staff=True,
        )

    def test_login_required(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_dashboard_is_available_for_admin(self):
        self.client.login(username="admin", password="StrongPassword123!")
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Tableau de bord administratif")

    def test_csv_export(self):
        self.client.login(username="admin", password="StrongPassword123!")
        response = self.client.get(reverse("export_users_csv"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "text/csv")
        self.assertIn("users_export.csv", response["Content-Disposition"])
