from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify


def _feature_list(value):
    """Turn a newline-separated text field into a clean list."""
    if not value:
        return []
    return [line.strip() for line in value.splitlines() if line.strip()]


class SingletonModel(models.Model):
    """Base model that keeps a single row (used for global site content)."""

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class SiteSettings(SingletonModel):
    company_name = models.CharField(max_length=120, default="MarkSense")
    tagline = models.CharField(
        max_length=200,
        default="Sensing the future of critical infrastructure",
        help_text="Short brand line used in the footer and metadata.",
    )
    logo = models.ImageField(
        upload_to="brand/",
        blank=True,
        help_text="Optional. Leave empty to use the built-in MarkSense wordmark.",
    )
    favicon = models.ImageField(upload_to="brand/", blank=True)

    email = models.EmailField(default="hello@marksense.io")
    sales_email = models.EmailField(default="sales@marksense.io", blank=True)
    phone = models.CharField(max_length=40, default="+92 51 111 000 000")
    phone_secondary = models.CharField(max_length=40, blank=True)
    address = models.CharField(
        max_length=250, default="MarkSense HQ, Innovation Avenue, Islamabad, Pakistan"
    )
    office_hours = models.CharField(
        max_length=160, default="Monday – Friday, 9:00 – 18:00 (PKT)"
    )

    linkedin_url = models.URLField(blank=True, default="https://www.linkedin.com/")
    x_url = models.URLField(blank=True, default="https://x.com/")
    facebook_url = models.URLField(blank=True, default="https://www.facebook.com/")
    youtube_url = models.URLField(blank=True, default="https://www.youtube.com/")
    instagram_url = models.URLField(blank=True)

    footer_about = models.TextField(
        default=(
            "MarkSense builds intelligent monitoring, predictive maintenance and "
            "security platforms for the energy, infrastructure, pipeline and telecom "
            "industries. We turn complex operational data into confident decisions."
        )
    )
    copyright_text = models.CharField(
        max_length=200, default="© 2026 MarkSense. All rights reserved."
    )
    cta_eyebrow = models.CharField(max_length=100, default="Let's build something resilient")
    cta_title = models.CharField(
        max_length=200, default="Ready to see your operations in a new light?"
    )
    cta_text = models.TextField(
        default=(
            "Talk to our specialists about your assets, sites and goals. We will map "
            "the right sensing, analytics and protection strategy for you."
        )
    )
    cta_label = models.CharField(max_length=60, default="Book a consultation")
    newsletter_text = models.CharField(
        max_length=220,
        default="Monthly field notes on industrial AI, asset integrity and security.",
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Site settings"
        verbose_name_plural = "Site settings"

    def __str__(self):
        return self.company_name

    @property
    def phone_href(self):
        return "tel:" + "".join(ch for ch in self.phone if ch.isdigit() or ch == "+")


class HeroSection(SingletonModel):
    eyebrow = models.CharField(
        max_length=120, default="Industrial AI · IoT · Digital twins"
    )
    title = models.CharField(max_length=160, default="Sense what others miss.")
    title_accent = models.CharField(
        max_length=160, default="Protect what matters most."
    )
    subtitle = models.TextField(
        default=(
            "MarkSense unifies real-time monitoring, AI and digital twins to keep "
            "critical assets healthy, pipelines secure and operations always on."
        )
    )
    primary_cta_label = models.CharField(max_length=60, default="Explore solutions")
    primary_cta_url = models.CharField(max_length=200, default="/solutions/")
    secondary_cta_label = models.CharField(max_length=60, default="Talk to an expert")
    secondary_cta_url = models.CharField(max_length=200, default="/contact/")
    image = models.ImageField(
        upload_to="hero/",
        blank=True,
        help_text="Main hero visual. A 1600×1200 image works best.",
    )
    image_alt = models.CharField(
        max_length=200, default="MarkSense operations intelligence dashboard"
    )
    badge_value = models.CharField(max_length=20, default="99.98%")
    badge_label = models.CharField(max_length=80, default="Asset uptime observed")
    secondary_badge_value = models.CharField(max_length=20, default="24/7")
    secondary_badge_label = models.CharField(
        max_length=80, default="Real-time monitoring"
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Homepage hero"
        verbose_name_plural = "Homepage hero"

    def __str__(self):
        return "Homepage hero"


class PageHeader(models.Model):
    class Key(models.TextChoices):
        ABOUT = "about", "About us"
        SOLUTIONS = "solutions", "Solutions"
        SERVICES = "services", "Services"
        CONTACT = "contact", "Contact us"

    key = models.CharField(max_length=30, choices=Key.choices, unique=True)
    eyebrow = models.CharField(max_length=100)
    title = models.CharField(max_length=180)
    subtitle = models.TextField()
    image = models.ImageField(upload_to="pages/", blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["key"]
        verbose_name = "Page header"
        verbose_name_plural = "Page headers"

    def __str__(self):
        return self.get_key_display()


class Stat(models.Model):
    value = models.CharField(max_length=20, help_text="For example: 18, 99.9, 24/7")
    suffix = models.CharField(max_length=10, blank=True, help_text="For example: +, %")
    label = models.CharField(max_length=120)
    icon = models.CharField(
        max_length=60, default="bi-graph-up-arrow", help_text="Bootstrap Icons class"
    )
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Impact statistic"
        verbose_name_plural = "Impact statistics"

    def __str__(self):
        return f"{self.value}{self.suffix} — {self.label}"


class Industry(models.Model):
    name = models.CharField(max_length=80)
    icon = models.CharField(max_length=60, default="bi-buildings")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name_plural = "Trusted industries"

    def __str__(self):
        return self.name


class SolutionCategory(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    tagline = models.CharField(max_length=180)
    description = models.TextField()
    icon = models.CharField(max_length=60, default="bi-cpu")
    image = models.ImageField(upload_to="categories/", blank=True)
    order = models.PositiveIntegerField(default=0)
    is_future = models.BooleanField(
        default=False, help_text="Future solutions are shown in a separate section."
    )

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Solution category"
        verbose_name_plural = "Solution categories"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("website:solutions") + f"#{self.slug}"


class Solution(models.Model):
    class Status(models.TextChoices):
        LIVE = "live", "Live"
        PILOT = "pilot", "Pilot"
        ROADMAP = "roadmap", "On the roadmap"

    category = models.ForeignKey(
        SolutionCategory, on_delete=models.CASCADE, related_name="solutions"
    )
    name = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    tagline = models.CharField(max_length=200)
    summary = models.TextField(
        help_text="Short description shown on cards and in search results."
    )
    description = models.TextField(
        help_text="Full description. Leave a blank line between paragraphs."
    )
    features = models.TextField(
        blank=True,
        help_text="One capability per line. These appear as a checklist.",
    )
    outcomes = models.TextField(
        blank=True,
        help_text="Optional. One business outcome per line.",
    )
    icon = models.CharField(max_length=60, default="bi-diagram-3")
    image = models.ImageField(upload_to="solutions/", blank=True)
    image_alt = models.CharField(max_length=200, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.LIVE)
    is_featured = models.BooleanField(default=False)
    is_future = models.BooleanField(
        default=False,
        editable=False,
        help_text="Automatically follows the category's future flag.",
    )
    order = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Solution"
        verbose_name_plural = "Solutions"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        if self.category_id:
            self.is_future = self.category.is_future
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("website:solution_detail", kwargs={"slug": self.slug})

    @property
    def feature_list(self):
        return _feature_list(self.features)

    @property
    def outcome_list(self):
        return _feature_list(self.outcomes)

    @property
    def paragraphs(self):
        return [p.strip() for p in self.description.split("\n\n") if p.strip()]

    @property
    def cover_image(self):
        return self.image or self.category.image


class Service(models.Model):
    title = models.CharField(max_length=140)
    summary = models.TextField()
    icon = models.CharField(max_length=60, default="bi-gear-wide-connected")
    features = models.TextField(
        blank=True, help_text="One deliverable per line."
    )
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title

    @property
    def feature_list(self):
        return _feature_list(self.features)


class Value(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    icon = models.CharField(max_length=60, default="bi-shield-check")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.title


class ApproachStep(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    icon = models.CharField(max_length=60, default="bi-activity")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Approach step"
        verbose_name_plural = "Approach steps"

    def __str__(self):
        return self.title


class TeamRole(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    icon = models.CharField(max_length=60, default="bi-people")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Team discipline"
        verbose_name_plural = "Team disciplines"

    def __str__(self):
        return self.title


class Milestone(models.Model):
    year = models.CharField(max_length=10)
    title = models.CharField(max_length=120)
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"{self.year} — {self.title}"


class AboutPage(SingletonModel):
    story_title = models.CharField(
        max_length=180, default="Built where physical assets meet intelligent software."
    )
    story_body = models.TextField(
        default=(
            "MarkSense began with a simple observation: the world's most critical "
            "infrastructure is still monitored with fragmented tools, manual rounds and "
            "reactive maintenance.\n\n"
            "We bring sensing, computer vision, AI and digital twins together in one "
            "operating picture — so engineers can see asset health in real time, predict "
            "failures weeks in advance and respond with confidence.\n\n"
            "Today our platforms support energy, pipeline, telecom and premise-security "
            "teams across complex, high-consequence environments."
        ),
        help_text="Leave a blank line between paragraphs.",
    )
    story_image = models.ImageField(upload_to="about/", blank=True)
    story_image_alt = models.CharField(
        max_length=200, default="MarkSense engineers reviewing operations data"
    )
    mission = models.TextField(
        default=(
            "To make every critical asset observable, predictable and protected — "
            "through intelligent sensing that people can trust."
        )
    )
    vision = models.TextField(
        default=(
            "A world where no essential service fails without warning, and where "
            "operators act on insight instead of guesswork."
        )
    )
    approach_title = models.CharField(
        max_length=160, default="One partner from sensor to decision."
    )
    approach_body = models.TextField(
        default=(
            "We combine field instrumentation, edge computing, secure connectivity, "
            "AI models and human-centred dashboards. That means fewer vendors, faster "
            "deployments and a single source of truth for your operations."
        )
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "About page content"
        verbose_name_plural = "About page content"

    def __str__(self):
        return "About page content"

    @property
    def story_paragraphs(self):
        return [p.strip() for p in self.story_body.split("\n\n") if p.strip()]


class Faq(models.Model):
    question = models.CharField(max_length=220)
    answer = models.TextField()
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"

    def __str__(self):
        return self.question


class ContactMessage(models.Model):
    class Interest(models.TextChoices):
        GENERAL = "general", "General enquiry"
        ENERGY = "energy", "Energy management"
        INFRASTRUCTURE = "infrastructure", "Infrastructure & predictive maintenance"
        PIPELINES = "pipelines", "Pipeline integrity"
        SECURITY = "security", "Premise security & monitoring"
        TELECOM = "telecom", "Telecom solutions"
        PARTNERSHIP = "partnership", "Partnership"
        CAREERS = "careers", "Careers"

    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True)
    company = models.CharField(max_length=140, blank=True)
    interest = models.CharField(
        max_length=30, choices=Interest.choices, default=Interest.GENERAL
    )
    message = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)
    is_read = models.BooleanField(default=False)
    is_archived = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Contact message"
        verbose_name_plural = "Contact messages"

    def __str__(self):
        return f"{self.name} — {self.get_interest_display()}"


class NewsletterSubscriber(models.Model):
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(default=timezone.now)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Newsletter subscriber"
        verbose_name_plural = "Newsletter subscribers"

    def __str__(self):
        return self.email
