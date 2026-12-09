from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from hospitals.models import Hospital, HospitalTemplate
from memberships.models import HospitalMembership


User = get_user_model()


class HospitalWebsiteTemplateTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.hospital = Hospital.objects.create(
            name="Riverside Medical Centre",
            registration_number="RIVER-TEMPLATE-TEST",
            email="hello@riverside.test",
            phone="+91 22 5555 0101",
            address="10 River Road",
            city="Mumbai",
            state="Maharashtra",
        )
        cls.admin = User.objects.create_user(
            username="riverside-admin",
            email="admin@riverside.test",
            password="test-password",
        )
        cls.super_admin = User.objects.create_superuser(
            username="platform-template-admin",
            email="platform-templates@riverside.test",
            password="test-password",
        )
        HospitalMembership.objects.create(
            user=cls.admin,
            hospital=cls.hospital,
            role=HospitalMembership.Role.HOSPITAL_ADMIN,
        )
        cls.design_codes = [
            "MODERN_BLUE",
            "WELLNESS_GREEN",
            "PREMIUM_CARE",
            "COMMUNITY_HEALTH",
            "CHILDRENS_HOSPITAL",
        ]

    def test_gallery_lists_five_available_designs(self):
        self.client.force_login(self.admin)

        response = self.client.get(reverse("hospital_template_gallery"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            set(response.context["templates"].values_list("template_code", flat=True)),
            set(self.design_codes),
        )

    def test_create_hospital_form_offers_all_five_designs(self):
        self.client.force_login(self.super_admin)

        response = self.client.get(reverse("hospital_create"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["form"].fields["template"].queryset.count(), 5)
        for name in (
            "Modern Medical Blue",
            "Wellness &amp; Nature",
            "Premium Care",
            "Community Health",
            "Children&#x27;s Hospital",
        ):
            self.assertContains(response, name)

    def test_create_hospital_form_links_to_a_full_demo_for_each_design(self):
        self.client.force_login(self.super_admin)

        form_response = self.client.get(reverse("hospital_create"))
        for code in self.design_codes:
            with self.subTest(template_code=code):
                demo_response = self.client.get(
                    reverse("super_admin_template_demo", args=[code]),
                    follow=True,
                )
                self.assertEqual(demo_response.status_code, 200)
                self.assertContains(
                    demo_response,
                    f"website-theme-{code.lower()}",
                )
                self.assertContains(demo_response, "Patient Portal")
                self.assertContains(demo_response, "Book Appointment")
                self.assertContains(
                    form_response,
                    reverse("super_admin_template_demo", args=[code]),
                )

    def test_hospital_admin_can_select_design_and_it_is_used_publicly(self):
        self.client.force_login(self.admin)
        selected_design = HospitalTemplate.objects.get(
            template_code="WELLNESS_GREEN"
        )

        response = self.client.post(
            reverse("hospital_template_gallery"),
            {"template": selected_design.pk},
        )

        self.assertRedirects(response, reverse("hospital_template_gallery"))
        self.hospital.refresh_from_db()
        self.assertEqual(self.hospital.template, selected_design)

        public_response = self.client.get(
            reverse("public_hospital_website", args=[self.hospital.pk]),
            follow=True,
        )
        self.assertEqual(public_response.status_code, 200)
        self.assertContains(public_response, "website-theme-wellness_green")

    def test_each_template_preview_renders_for_hospital_admin(self):
        self.client.force_login(self.admin)

        for code in self.design_codes:
            with self.subTest(template_code=code):
                response = self.client.get(
                    reverse("hospital_template_preview", args=[code]),
                    follow=True,
                )
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, f"website-theme-{code.lower()}")
                self.assertContains(response, "Book Appointment")

    def test_theme_remains_active_across_existing_pages_and_can_be_cleared(self):
        self.client.force_login(self.super_admin)
        self.client.get(
            reverse(
                "super_admin_template_demo",
                args=["COMMUNITY_HEALTH"],
            )
        )

        for page_name in (
            "landing",
            "book_appointment",
            "patient_portal",
            "doctors_directory",
            "services_view",
            "portals_gateway",
        ):
            with self.subTest(page=page_name):
                page_response = self.client.get(reverse(page_name))
                self.assertEqual(page_response.status_code, 200)
                self.assertContains(
                    page_response,
                    "website-theme-community_health",
                )

        reset_response = self.client.get(reverse("clear_website_theme"), follow=True)
        self.assertEqual(reset_response.status_code, 200)
        self.assertContains(reset_response, '<body class="index-page">')


class HospitalOnboardingAndSecurityTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.super_admin = User.objects.create_superuser(
            username="superadmin-test",
            email="superadmin@test.local",
            password="StrongPassword123!",
        )

    def _hospital_payload(self, **overrides):
        data = {
            "name": "Metro Care Hospital",
            "registration_number": "METRO-2026-001",
            "email": "contact@metrocare.test",
            "phone": "+91 9876543210",
            "address": "42 Health Avenue",
            "city": "Bengaluru",
            "state": "Karnataka",
            "country": "India",
            "postal_code": "560001",
            "status": Hospital.Status.ACTIVE,
        }
        data.update(overrides)
        return data

    def test_create_hospital_with_hospital_admin(self):
        self.client.force_login(self.super_admin)
        payload = self._hospital_payload(
            create_admin="on",
            **{
                "admin-first_name": "Asha",
                "admin-last_name": "Menon",
                "admin-email": "asha.admin@metrocare.test",
                "admin-password": "AdminPassword123!",
                "admin-confirm_password": "AdminPassword123!",
            },
        )
        response = self.client.post(reverse("hospital_create"), payload)
        self.assertRedirects(response, reverse("hospital_list"))

        hospital = Hospital.objects.get(registration_number="METRO-2026-001")
        self.assertTrue(hasattr(hospital, "settings"))

        admin_user = User.objects.get(email="asha.admin@metrocare.test")
        membership = HospitalMembership.objects.get(user=admin_user, hospital=hospital)
        self.assertEqual(membership.role, HospitalMembership.Role.HOSPITAL_ADMIN)
        self.assertTrue(membership.is_active)

        # Verify the newly created Hospital Admin can log in and access their dashboard
        self.client.logout()
        login_resp = self.client.post(
            reverse("hospital_admin_login"),
            {"email": "asha.admin@metrocare.test", "password": "AdminPassword123!"},
        )
        self.assertRedirects(login_resp, reverse("hospital_admin_dashboard"))
        dash_resp = self.client.get(reverse("hospital_admin_dashboard"))
        self.assertEqual(dash_resp.status_code, 200)

    def test_create_hospital_without_admin_still_works(self):
        self.client.force_login(self.super_admin)
        payload = self._hospital_payload(
            name="Solo Clinic",
            registration_number="SOLO-2026-001",
            email="info@soloclinic.test",
        )
        response = self.client.post(reverse("hospital_create"), payload)
        self.assertRedirects(response, reverse("hospital_list"))
        hospital = Hospital.objects.get(registration_number="SOLO-2026-001")
        self.assertEqual(hospital.memberships.count(), 0)

    def test_create_hospital_admin_password_mismatch_rolls_back_hospital(self):
        self.client.force_login(self.super_admin)
        payload = self._hospital_payload(
            name="Rollback Hospital",
            registration_number="ROLL-2026-001",
            email="info@rollback.test",
            create_admin="on",
            **{
                "admin-first_name": "Test",
                "admin-last_name": "User",
                "admin-email": "admin@rollback.test",
                "admin-password": "AdminPassword123!",
                "admin-confirm_password": "DifferentPassword123!",
            },
        )
        response = self.client.post(reverse("hospital_create"), payload)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Hospital.objects.filter(registration_number="ROLL-2026-001").exists())
        self.assertFalse(User.objects.filter(email="admin@rollback.test").exists())

    def test_add_hospital_admin_on_existing_hospital(self):
        self.client.force_login(self.super_admin)
        hospital = Hospital.objects.create(
            name="Existing Care",
            registration_number="EXIST-2026-001",
            email="info@existingcare.test",
            phone="1234567890",
            address="1 Main St",
            city="Pune",
            state="Maharashtra",
        )
        response = self.client.post(
            reverse("hospital_add_admin", args=[hospital.pk]),
            {
                "admin-first_name": "Vikram",
                "admin-last_name": "Rao",
                "admin-email": "vikram@existingcare.test",
                "admin-password": "AdminPassword123!",
                "admin-confirm_password": "AdminPassword123!",
            },
        )
        self.assertRedirects(response, reverse("hospital_detail", args=[hospital.pk]))
        self.assertTrue(
            HospitalMembership.objects.filter(
                hospital=hospital,
                user__email="vikram@existingcare.test",
                role=HospitalMembership.Role.HOSPITAL_ADMIN,
                is_active=True,
            ).exists()
        )

    def test_super_admin_can_access_audit_trail(self):
        self.client.force_login(self.super_admin)
        response = self.client.get(reverse("audit_log_list"))
        self.assertEqual(response.status_code, 200)

    def test_notifications_mark_as_read_requires_post(self):
        from notifications.models import Notification

        notif = Notification.objects.create(
            user=self.super_admin,
            title="Test",
            message="Hello",
        )
        self.client.force_login(self.super_admin)
        get_resp = self.client.get(reverse("mark_as_read", args=[notif.pk]))
        self.assertEqual(get_resp.status_code, 405)
        notif.refresh_from_db()
        self.assertFalse(notif.is_read)

        post_resp = self.client.post(reverse("mark_as_read", args=[notif.pk]))
        self.assertRedirects(post_resp, reverse("notification_list"))
        notif.refresh_from_db()
        self.assertTrue(notif.is_read)

    def test_appointment_list_handles_invalid_query_params(self):
        hospital = Hospital.objects.create(
            name="Filter Test Hosp",
            registration_number="FILT-2026-001",
            email="info@filtertest.test",
            phone="1234567890",
            address="1 Main St",
            city="Pune",
            state="Maharashtra",
        )
        admin_user = User.objects.create_user(
            username="filteradmin@test.local",
            email="filteradmin@test.local",
            password="AdminPassword123!",
        )
        HospitalMembership.objects.create(
            user=admin_user,
            hospital=hospital,
            role=HospitalMembership.Role.HOSPITAL_ADMIN,
        )
        self.client.force_login(admin_user)
        resp = self.client.get(reverse("appointment_list") + "?doctor=abc&date=not-a-date")
        self.assertEqual(resp.status_code, 200)
