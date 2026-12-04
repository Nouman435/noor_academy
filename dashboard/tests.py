from io import BytesIO
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from blog.models import Category, Post
from leads.models import ContactMessage, LeadStatus, TrialRequest


class DashboardAccessTests(TestCase):
    def test_anonymous_user_is_sent_to_the_custom_login(self):
        response = self.client.get(reverse("dashboard:home"))

        self.assertRedirects(
            response,
            f"{reverse('dashboard:login')}?next={reverse('dashboard:home')}",
        )

    def test_non_staff_account_cannot_sign_in(self):
        user = get_user_model().objects.create_user(username="student", password="test-pass")

        response = self.client.post(
            reverse("dashboard:login"),
            {"username": user.username, "password": "test-pass"},
        )

        self.assertContains(response, "not permitted")
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_staff_account_can_sign_in(self):
        user = get_user_model().objects.create_user(
            username="editor",
            password="test-pass",
            is_staff=True,
        )

        response = self.client.post(
            reverse("dashboard:login"),
            {"username": user.username, "password": "test-pass"},
        )

        self.assertRedirects(response, reverse("dashboard:home"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_dashboard_shortcut_redirects_to_the_content_manager(self):
        response = self.client.get(reverse("dashboard-shortcut"))

        self.assertRedirects(response, reverse("dashboard:home"), fetch_redirect_response=False)

    def test_django_admin_remains_available(self):
        response = self.client.get(reverse("admin:index"))

        self.assertRedirects(
            response,
            f"{reverse('admin:login')}?next={reverse('admin:index')}",
        )

    def test_non_superuser_cannot_manage_users(self):
        user = get_user_model().objects.create_user(
            username="staff",
            password="test-pass",
            is_staff=True,
        )
        self.client.force_login(user)

        response = self.client.get(
            reverse("dashboard:section", kwargs={"section": "users"})
        )

        self.assertEqual(response.status_code, 403)


class DashboardPostTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.staff = user_model.objects.create_user(
            username="editor",
            password="test-pass",
            is_staff=True,
            is_superuser=True,
        )
        self.client.force_login(self.staff)
        self.category = Category.objects.create(name="Tajweed")
        self.media_dir = TemporaryDirectory()
        self.settings_override = override_settings(MEDIA_ROOT=self.media_dir.name)
        self.settings_override.enable()
        self.addCleanup(self.settings_override.disable)
        self.addCleanup(self.media_dir.cleanup)

    def test_management_sections_and_forms_render(self):
        section_keys = (
            "posts",
            "categories",
            "courses",
            "course-levels",
            "site-settings",
            "teachers",
            "testimonials",
            "faqs",
            "pricing-plans",
            "legal-pages",
            "trial-requests",
            "contact-messages",
            "subscribers",
            "site-domains",
            "users",
            "groups",
            "editor-uploads",
        )

        for section in section_keys:
            with self.subTest(section=section):
                if section == "site-settings":
                    response = self.client.get(
                        reverse("dashboard:section", kwargs={"section": section}),
                        follow=True,
                    )
                else:
                    response = self.client.get(
                        reverse("dashboard:add", kwargs={"section": section})
                    )
                self.assertEqual(response.status_code, 200)
                if section == "posts":
                    self.assertContains(response, 'name="cover_image"')
                    self.assertContains(response, "summernote")

    def test_staff_can_update_lead_status_and_export_csv(self):
        trial = TrialRequest.objects.create(
            full_name="Amina Noor",
            email="amina@example.com",
            phone="+923001234567",
            country="Pakistan",
        )
        ContactMessage.objects.create(
            name="Amina Noor",
            email="amina@example.com",
            subject="Class timings",
            message="Please share available timings.",
        )
        list_url = reverse("dashboard:section", kwargs={"section": "trial-requests"})
        new_status_response = self.client.get(list_url, {"f_status": LeadStatus.NEW})
        self.assertContains(new_status_response, "Amina Noor")

        response = self.client.post(
            list_url,
            {"selected": [str(trial.pk)], "bulk_status": LeadStatus.CONTACTED},
        )

        self.assertRedirects(response, list_url)
        trial.refresh_from_db()
        self.assertEqual(trial.status, LeadStatus.CONTACTED)
        contacted_response = self.client.get(list_url, {"f_status": LeadStatus.CONTACTED})
        self.assertContains(contacted_response, "Amina Noor")

        export_response = self.client.get(
            reverse("dashboard:export", kwargs={"section": "contact-messages"})
        )
        self.assertEqual(export_response["Content-Type"], "text/csv")
        self.assertIn(b"Amina Noor", export_response.content)

    def test_blog_bulk_action_and_user_password_change(self):
        post = Post.objects.create(
            title="Draft article",
            content="Article content",
            status=Post.DRAFT,
        )
        response = self.client.post(
            reverse("dashboard:section", kwargs={"section": "posts"}),
            {"selected": [str(post.pk)], "bulk_action": "publish"},
        )
        self.assertRedirects(
            response,
            reverse("dashboard:section", kwargs={"section": "posts"}),
        )
        post.refresh_from_db()
        self.assertEqual(post.status, Post.PUBLISHED)

        user = get_user_model().objects.create_user(
            username="new-editor",
            password="old-pass",
        )
        response = self.client.post(
            reverse("dashboard:user-password", kwargs={"pk": user.pk}),
            {
                "new_password1": "A-new-strong-password-784!",
                "new_password2": "A-new-strong-password-784!",
            },
        )
        self.assertRedirects(
            response,
            reverse("dashboard:edit", kwargs={"section": "users", "pk": user.pk}),
        )
        user.refresh_from_db()
        self.assertTrue(user.check_password("A-new-strong-password-784!"))

    def test_superuser_can_create_a_staff_account_from_the_dashboard(self):
        response = self.client.post(
            reverse("dashboard:add", kwargs={"section": "users"}),
            {
                "username": "content-editor",
                "email": "editor@example.com",
                "is_active": "on",
                "is_staff": "on",
                "password1": "A-different-strong-password-731!",
                "password2": "A-different-strong-password-731!",
            },
        )

        self.assertRedirects(
            response,
            reverse("dashboard:section", kwargs={"section": "users"}),
        )
        editor = get_user_model().objects.get(username="content-editor")
        self.assertTrue(editor.is_staff)
        self.assertTrue(editor.check_password("A-different-strong-password-731!"))

    def test_staff_can_create_a_blog_post_with_a_cover_image(self):
        image_buffer = BytesIO()
        Image.new("RGB", (2, 2), color="green").save(image_buffer, format="PNG")
        image = SimpleUploadedFile(
            "cover.png",
            image_buffer.getvalue(),
            content_type="image/png",
        )
        published_at = timezone.now().strftime("%Y-%m-%d %H:%M:%S")

        response = self.client.post(
            reverse("dashboard:add", kwargs={"section": "posts"}),
            {
                "title": "Learning Tajweed",
                "author_name": "Noor Academy",
                "content": "<p>Lesson content</p>",
                "category": self.category.pk,
                "status": Post.PUBLISHED,
                "published_at": published_at,
                "cover_image": image,
            },
        )

        self.assertRedirects(response, reverse("dashboard:section", kwargs={"section": "posts"}))
        post = Post.objects.get(title="Learning Tajweed")
        self.assertEqual(post.author, self.staff)
        self.assertTrue(post.cover_image.name.startswith("blog/"))
        self.assertTrue(post.cover_image.storage.exists(post.cover_image.name))
