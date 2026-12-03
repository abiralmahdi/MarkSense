from django.contrib import admin
from django.utils.html import format_html

from .models import (
    AboutPage,
    ApproachStep,
    ContactMessage,
    Faq,
    HeroSection,
    Industry,
    Milestone,
    NewsletterSubscriber,
    PageHeader,
    Service,
    SiteSettings,
    Solution,
    SolutionCategory,
    Stat,
    TeamRole,
    Value,
)


def image_preview(obj, field_name, height=70):
    field = getattr(obj, field_name, None)
    if not field:
        return "—"
    try:
        url = field.url
    except ValueError:
        return "—"
    return format_html(
        '<img src="{}" alt="" style="height:{}px;width:auto;border-radius:8px;'
        'border:1px solid #dbe4f0;object-fit:cover;" />',
        url,
        height,
    )


class SingletonAdminMixin:
    def has_add_permission(self, request):
        return not self.model.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(SiteSettings)
class SiteSettingsAdmin(SingletonAdminMixin, admin.ModelAdmin):
    fieldsets = (
        (
            "Brand",
            {"fields": ("company_name", "tagline", "logo", "favicon", "logo_preview")},
        ),
        (
            "Contact details",
            {
                "fields": (
                    "email",
                    "sales_email",
                    "phone",
                    "phone_secondary",
                    "address",
                    "office_hours",
                )
            },
        ),
        (
            "Social profiles",
            {
                "fields": (
                    "linkedin_url",
                    "x_url",
                    "facebook_url",
                    "youtube_url",
                    "instagram_url",
                ),
                "classes": ("collapse",),
            },
        ),
        (
            "Footer & calls to action",
            {
                "fields": (
                    "footer_about",
                    "cta_eyebrow",
                    "cta_title",
                    "cta_text",
                    "cta_label",
                    "newsletter_text",
                    "copyright_text",
                )
            },
        ),
        ("History", {"fields": ("updated_at",), "classes": ("collapse",)}),
    )
    readonly_fields = ("logo_preview", "updated_at")

    @admin.display(description="Logo preview")
    def logo_preview(self, obj):
        return image_preview(obj, "logo", 56)


@admin.register(HeroSection)
class HeroSectionAdmin(SingletonAdminMixin, admin.ModelAdmin):
    fieldsets = (
        (
            "Copy",
            {
                "fields": (
                    "eyebrow",
                    "title",
                    "title_accent",
                    "subtitle",
                    "primary_cta_label",
                    "primary_cta_url",
                    "secondary_cta_label",
                    "secondary_cta_url",
                )
            },
        ),
        ("Visual", {"fields": ("image", "image_alt", "image_preview")}),
        (
            "Floating metrics",
            {
                "fields": (
                    "badge_value",
                    "badge_label",
                    "secondary_badge_value",
                    "secondary_badge_label",
                )
            },
        ),
        ("History", {"fields": ("updated_at",), "classes": ("collapse",)}),
    )
    readonly_fields = ("image_preview", "updated_at")

    @admin.display(description="Image preview")
    def image_preview(self, obj):
        return image_preview(obj, "image", 160)


@admin.register(AboutPage)
class AboutPageAdmin(SingletonAdminMixin, admin.ModelAdmin):
    fieldsets = (
        ("Story", {"fields": ("story_title", "story_body", "story_image", "story_image_alt", "image_preview")}),
        ("Purpose", {"fields": ("mission", "vision")}),
        ("Approach", {"fields": ("approach_title", "approach_body")}),
        ("History", {"fields": ("updated_at",), "classes": ("collapse",)}),
    )
    readonly_fields = ("image_preview", "updated_at")

    @admin.display(description="Story image")
    def image_preview(self, obj):
        return image_preview(obj, "story_image", 140)


@admin.register(PageHeader)
class PageHeaderAdmin(admin.ModelAdmin):
    list_display = ("get_key_display", "eyebrow", "title", "updated_at")
    readonly_fields = ("updated_at", "image_preview")
    fields = ("key", "eyebrow", "title", "subtitle", "image", "image_preview")

    @admin.display(description="Image")
    def image_preview(self, obj):
        return image_preview(obj, "image", 100)


@admin.register(Stat)
class StatAdmin(admin.ModelAdmin):
    list_display = ("value", "suffix", "label", "icon", "order")
    list_editable = ("order",)
    search_fields = ("label",)


@admin.register(Industry)
class IndustryAdmin(admin.ModelAdmin):
    list_display = ("name", "icon", "order")
    list_editable = ("order",)
    search_fields = ("name",)


class SolutionInline(admin.TabularInline):
    model = Solution
    extra = 0
    fields = ("name", "tagline", "status", "order")
    show_change_link = True


@admin.register(SolutionCategory)
class SolutionCategoryAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "tagline",
        "solution_total",
        "is_future",
        "order",
    )
    list_editable = ("order", "is_future")
    list_filter = ("is_future",)
    search_fields = ("name", "tagline", "description")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [SolutionInline]
    fields = (
        "name",
        "slug",
        "tagline",
        "description",
        "icon",
        "image",
        "image_preview",
        "is_future",
        "order",
    )
    readonly_fields = ("image_preview",)

    @admin.display(description="Solutions", ordering="solutions__count")
    def solution_total(self, obj):
        return obj.solutions.count()

    @admin.display(description="Image")
    def image_preview(self, obj):
        return image_preview(obj, "image", 90)


@admin.register(Solution)
class SolutionAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "category",
        "status",
        "is_featured",
        "order",
        "updated_at",
    )
    list_editable = ("is_featured", "order")
    list_filter = ("category", "status", "is_featured")
    search_fields = ("name", "tagline", "summary", "description", "features")
    prepopulated_fields = {"slug": ("name",)}
    autocomplete_fields = ("category",)
    date_hierarchy = "updated_at"
    fieldsets = (
        (
            "Placement",
            {"fields": ("category", "name", "slug", "status", "is_featured", "order")},
        ),
        (
            "Story",
            {"fields": ("tagline", "summary", "description", "features", "outcomes")},
        ),
        ("Visual", {"fields": ("icon", "image", "image_alt", "image_preview")}),
        ("History", {"fields": ("updated_at",), "classes": ("collapse",)}),
    )
    readonly_fields = ("image_preview", "updated_at")

    @admin.display(description="Image")
    def image_preview(self, obj):
        return image_preview(obj, "image", 150)


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("title", "icon", "order")
    list_editable = ("order",)
    search_fields = ("title", "summary")
    fields = ("title", "summary", "icon", "features", "order")


@admin.register(Value)
class ValueAdmin(admin.ModelAdmin):
    list_display = ("title", "icon", "order")
    list_editable = ("order",)
    fields = ("title", "description", "icon", "order")


@admin.register(ApproachStep)
class ApproachStepAdmin(admin.ModelAdmin):
    list_display = ("title", "icon", "order")
    list_editable = ("order",)
    fields = ("title", "description", "icon", "order")


@admin.register(TeamRole)
class TeamRoleAdmin(admin.ModelAdmin):
    list_display = ("title", "icon", "order")
    list_editable = ("order",)
    fields = ("title", "description", "icon", "order")


@admin.register(Milestone)
class MilestoneAdmin(admin.ModelAdmin):
    list_display = ("year", "title", "order")
    list_editable = ("order",)
    fields = ("year", "title", "description", "order")


@admin.register(Faq)
class FaqAdmin(admin.ModelAdmin):
    list_display = ("question", "is_active", "order")
    list_editable = ("is_active", "order")
    search_fields = ("question", "answer")
    fields = ("question", "answer", "is_active", "order")


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "interest", "company", "created_at", "is_read")
    list_filter = ("interest", "is_read", "is_archived", "created_at")
    search_fields = ("name", "email", "company", "message")
    date_hierarchy = "created_at"
    readonly_fields = ("name", "email", "phone", "company", "interest", "message", "created_at")
    fieldsets = (
        ("Enquiry", {"fields": ("name", "email", "phone", "company", "interest", "message", "created_at")}),
        ("Triage", {"fields": ("is_read", "is_archived")}),
    )
    actions = ("mark_read", "mark_unread", "archive", "unarchive")

    @admin.action(description="Mark selected messages as read")
    def mark_read(self, request, queryset):
        updated = queryset.update(is_read=True)
        self.message_user(request, f"{updated} message(s) marked as read.")

    @admin.action(description="Mark selected messages as unread")
    def mark_unread(self, request, queryset):
        updated = queryset.update(is_read=False)
        self.message_user(request, f"{updated} message(s) marked as unread.")

    @admin.action(description="Archive selected messages")
    def archive(self, request, queryset):
        updated = queryset.update(is_archived=True, is_read=True)
        self.message_user(request, f"{updated} message(s) archived.")

    @admin.action(description="Restore selected messages")
    def unarchive(self, request, queryset):
        updated = queryset.update(is_archived=False)
        self.message_user(request, f"{updated} message(s) restored.")


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ("email", "is_active", "created_at")
    list_filter = ("is_active", "created_at")
    search_fields = ("email",)
    actions = ("deactivate", "activate")

    @admin.action(description="Deactivate selected subscribers")
    def deactivate(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f"{updated} subscriber(s) deactivated.")

    @admin.action(description="Activate selected subscribers")
    def activate(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f"{updated} subscriber(s) activated.")
