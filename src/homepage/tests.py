from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import BlogPost, FeaturedItem, Project

# Use local file storage so tests never talk to S3.
LOCAL_STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}


@override_settings(STORAGES=LOCAL_STORAGES)
class ProjectDraftTests(TestCase):
    def setUp(self):
        self.live = Project.objects.create(title="Live App", description="live story", image="media/x.png")
        self.draft = Project.objects.create(
            title="Secret App", description="draft story", image="media/y.png", published=False
        )
        self.draft_url = reverse("homepage:software-log-detail", args=[f"secret-app-{self.draft.pk}"])

    def test_new_projects_are_published_by_default(self):
        self.assertTrue(self.live.published)

    def test_projects_list_hides_drafts(self):
        html = self.client.get(reverse("homepage:software-log")).content.decode()
        self.assertIn("Live App", html)
        self.assertNotIn("Secret App", html)

    def test_draft_detail_404s_for_visitors(self):
        self.assertEqual(self.client.get(self.draft_url).status_code, 404)

    def test_staff_can_preview_draft(self):
        staff = get_user_model().objects.create_user("me", password="pw", is_staff=True)
        self.client.force_login(staff)
        res = self.client.get(self.draft_url)
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "draft-banner")
        self.assertContains(res, 'content="noindex"')

    def test_non_staff_user_cannot_preview_draft(self):
        user = get_user_model().objects.create_user("someone", password="pw")
        self.client.force_login(user)
        self.assertEqual(self.client.get(self.draft_url).status_code, 404)

    def test_featured_draft_is_not_on_landing_page(self):
        FeaturedItem.objects.create(project=self.draft, order=0)
        html = self.client.get(reverse("homepage:home")).content.decode()
        self.assertNotIn("Secret App", html)

    def test_old_version_page_hides_drafts(self):
        html = self.client.get(reverse("homepage:index")).content.decode()
        self.assertNotIn("Secret App", html)


@override_settings(STORAGES=LOCAL_STORAGES)
class BlogDraftTests(TestCase):
    def setUp(self):
        self.post = BlogPost.objects.create(title="Draft Post", content_markdown="hi", published=False)
        self.url = reverse("homepage:blog-detail", args=[self.post.slug])

    def test_draft_post_404s_for_visitors(self):
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_staff_can_preview_draft_post(self):
        staff = get_user_model().objects.create_user("me", password="pw", is_staff=True)
        self.client.force_login(staff)
        self.assertContains(self.client.get(self.url), "draft-banner")
