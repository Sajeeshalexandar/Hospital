from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from hospitals.models import Hospital
from memberships.models import HospitalMembership


User = get_user_model()


class SuperAdminNavigationPagesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.super_admin = User.objects.create_superuser(
            username="platform-admin",
            email="platform@example.test",
            password="test-password",
        )
        cls.hospital = Hospital.objects.create(
            name="Northside Hospital",
            registration_number="NORTHSIDE-NAV-TEST",
            email="contact@northside.test",
            phone="+91 22 5555 0202",
            address="20 North Road",
            city="Pune",
            state="Maharashtra",
        )
        cls.staff_user = User.objects.create_user(
            username="northside-staff",
            email="staff@northside.test",
            password="test-password",
        )
        HospitalMembership.objects.create(
            user=cls.staff_user,
            hospital=cls.hospital,
            role=HospitalMembership.Role.STAFF,
        )

    def test_users_and_memberships_navigation_pages_render_for_superadmin(self):
        self.client.force_login(self.super_admin)

        users_response = self.client.get(reverse("super_admin_users"))
        memberships_response = self.client.get(reverse("super_admin_memberships"))

        self.assertEqual(users_response.status_code, 200)
        self.assertContains(users_response, "staff@northside.test")
        self.assertEqual(memberships_response.status_code, 200)
        self.assertContains(memberships_response, "Northside Hospital")

    def test_users_and_memberships_pages_are_not_available_to_hospital_staff(self):
        self.client.force_login(self.staff_user)

        for page_name in ("super_admin_users", "super_admin_memberships"):
            with self.subTest(page=page_name):
                response = self.client.get(reverse(page_name))
                self.assertRedirects(
                    response,
                    reverse("super_admin_login"),
                    fetch_redirect_response=False,
                )
