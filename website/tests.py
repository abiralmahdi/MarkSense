from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import ContactMessage, NewsletterSubscriber, Solution, SolutionCategory

User = get_user_model()


class PublicPageTests(TestCase):
    def test_public_pages_render(self):
        for name in ["home", "about", "solutions", "services", "contact", "privacy", "terms"]:
            with self.subTest(page=name):
                response = self.client.get(reverse(f"website:{name}"))
                self.assertEqual(response.status_code, 200)

    def test_solution_detail_renders(self):
        category = SolutionCategory.objects.create(
            name="Energy Management",
            tagline="Know every kilowatt.",
            description="Energy monitoring for critical operations.",
        )
        solution = Solution.objects.create(
            category=category,
            name="MarkVision",
            tagline="Industrial energy intelligence, in real time.",
            summary="A live picture of energy performance.",
            description="First paragraph.\n\nSecond paragraph.",
            features="Real-time monitoring\nISO 50001 reporting",
        )
        response = self.client.get(solution.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "MarkVision")

    def test_future_flag_follows_category(self):
        category = SolutionCategory.objects.create(
            name="Future Solutions",
            tagline="What is next.",
            description="Emerging technology.",
            is_future=True,
        )
        solution = Solution.objects.create(
            category=category,
            name="PumpTwin",
            tagline="A digital twin for pumps.",
            summary="Predictive pump performance.",
            description="Details.",
        )
        self.assertTrue(solution.is_future)


class ContactFormTests(TestCase):
    def test_valid_submission_creates_message(self):
        response = self.client.post(
            reverse("website:contact"),
            {
                "name": "Ayesha Khan",
                "email": "ayesha@example.com",
                "phone": "+92 300 1234567",
                "company": "NorthGrid",
                "interest": "energy",
                "message": "We need energy monitoring across three substations.",
                "consent": "on",
                "website": "",
            },
        )
        self.assertRedirects(response, reverse("website:contact"))
        self.assertEqual(ContactMessage.objects.count(), 1)
        message = ContactMessage.objects.get()
        self.assertEqual(message.interest, ContactMessage.Interest.ENERGY)

    def test_short_message_is_rejected(self):
        response = self.client.post(
            reverse("website:contact"),
            {
                "name": "Ayesha Khan",
                "email": "ayesha@example.com",
                "interest": "general",
                "message": "Too short",
                "consent": "on",
                "website": "",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_honeypot_blocks_spam(self):
        response = self.client.post(
            reverse("website:contact"),
            {
                "name": "Bot",
                "email": "bot@example.com",
                "interest": "general",
                "message": "This message is long enough to pass validation.",
                "consent": "on",
                "website": "https://spam.example.com",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 0)


class NewsletterTests(TestCase):
    def test_subscribe_creates_active_subscriber(self):
        response = self.client.post(
            reverse("website:newsletter_subscribe"), {"email": "field@example.com"}
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            NewsletterSubscriber.objects.filter(
                email="field@example.com", is_active=True
            ).exists()
        )


class StaffAccessTests(TestCase):
    def setUp(self):
        self.staff = User.objects.create_user(
            username="editor",
            password="StrongPass!2026",
            email="editor@example.com",
            is_staff=True,
        )

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("website:staff_dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("website:staff_login"), response.url)

    def test_staff_can_log_in_and_view_dashboard(self):
        response = self.client.post(
            reverse("website:staff_login"),
            {"username": "editor", "password": "StrongPass!2026"},
        )
        self.assertRedirects(response, reverse("website:staff_dashboard"))
        dashboard = self.client.get(reverse("website:staff_dashboard"))
        self.assertEqual(dashboard.status_code, 200)

    def test_admin_requires_staff(self):
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 200)

        outsider = User.objects.create_user(
            username="visitor", password="StrongPass!2026"
        )
        self.client.force_login(outsider)
        response = self.client.get(reverse("admin:index"))
        self.assertEqual(response.status_code, 302)
