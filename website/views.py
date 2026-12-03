from django.conf import settings as django_settings
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import login, logout
from django.core.mail import send_mail
from django.db.models import Count, Prefetch
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import ContactForm, NewsletterForm, StaffAuthenticationForm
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


def _page_header(key):
    return PageHeader.objects.filter(key=key).first()


def _base_context():
    return {
        "site": SiteSettings.objects.first(),
        "nav_categories": SolutionCategory.objects.filter(is_future=False),
    }


def home(request):
    categories = (
        SolutionCategory.objects.filter(is_future=False)
        .prefetch_related("solutions")
        .annotate(solution_count=Count("solutions"))
    )
    featured = (
        Solution.objects.filter(is_featured=True, is_future=False)
        .select_related("category")[:3]
    )
    future = (
        Solution.objects.filter(is_future=True)
        .select_related("category")
        .order_by("order", "id")[:5]
    )
    context = {
        **_base_context(),
        "hero": HeroSection.objects.first(),
        "stats": Stat.objects.all(),
        "industries": Industry.objects.all(),
        "categories": categories,
        "featured_solutions": featured,
        "future_solutions": future,
        "values": Value.objects.all()[:4],
        "steps": ApproachStep.objects.all()[:4],
        "about": AboutPage.objects.first(),
        "faqs": Faq.objects.filter(is_active=True)[:5],
        "meta_title": "MarkSense — Industrial AI, monitoring & predictive intelligence",
        "meta_description": (
            "MarkSense unifies real-time monitoring, AI and digital twins for energy, "
            "infrastructure, pipelines, perimeter security and telecom operations."
        ),
    }
    return render(request, "website/home.html", context)


def about(request):
    context = {
        **_base_context(),
        "page": _page_header(PageHeader.Key.ABOUT),
        "about": AboutPage.objects.first(),
        "values": Value.objects.all(),
        "steps": ApproachStep.objects.all(),
        "team_roles": TeamRole.objects.all(),
        "milestones": Milestone.objects.all(),
        "stats": Stat.objects.all(),
        "faqs": Faq.objects.filter(is_active=True)[:4],
        "meta_title": "About MarkSense — Engineering clarity for critical operations",
        "meta_description": (
            "Learn how MarkSense combines sensing, AI, digital twins and field "
            "engineering to make critical infrastructure observable and predictable."
        ),
    }
    return render(request, "website/about.html", context)


def solutions(request):
    categories = (
        SolutionCategory.objects.filter(is_future=False)
        .prefetch_related(
            Prefetch("solutions", queryset=Solution.objects.filter(is_future=False))
        )
        .annotate(solution_count=Count("solutions"))
    )
    future = (
        SolutionCategory.objects.filter(is_future=True)
        .prefetch_related("solutions")
        .first()
    )
    context = {
        **_base_context(),
        "page": _page_header(PageHeader.Key.SOLUTIONS),
        "categories": categories,
        "future_category": future,
        "future_solutions": Solution.objects.filter(is_future=True).select_related(
            "category"
        ),
        "meta_title": "Solutions — Energy, infrastructure, pipelines, security & telecom",
        "meta_description": (
            "Explore MarkSense solutions: MarkVision, MarkTwin, MarkShield, "
            "MarkDroneGuard, MarkGuard, pipeline integrity and telecom intelligence."
        ),
    }
    return render(request, "website/solutions.html", context)


def solution_detail(request, slug):
    solution = get_object_or_404(
        Solution.objects.select_related("category"), slug=slug
    )
    related = (
        Solution.objects.filter(category=solution.category)
        .exclude(pk=solution.pk)[:3]
    )
    context = {
        **_base_context(),
        "solution": solution,
        "related": related,
        "meta_title": f"{solution.name} — MarkSense",
        "meta_description": solution.summary[:160],
    }
    return render(request, "website/solution_detail.html", context)


def services(request):
    context = {
        **_base_context(),
        "page": _page_header(PageHeader.Key.SERVICES),
        "services": Service.objects.all(),
        "steps": ApproachStep.objects.all(),
        "values": Value.objects.all()[:3],
        "faqs": Faq.objects.filter(is_active=True)[:4],
        "meta_title": "Services — Consulting, integration, deployment & managed monitoring",
        "meta_description": (
            "From assessment and system design to deployment, integration and "
            "24/7 managed monitoring, MarkSense supports the full asset lifecycle."
        ),
    }
    return render(request, "website/services.html", context)


def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            contact_message = form.save()
            _notify_team(contact_message)
            messages.success(
                request,
                "Thank you — your message is with our team. We typically respond within one business day.",
            )
            return redirect("website:contact")
        messages.error(
            request, "Please check the highlighted fields and try again."
        )
    else:
        form = ContactForm()
    context = {
        **_base_context(),
        "page": _page_header(PageHeader.Key.CONTACT),
        "form": form,
        "faqs": Faq.objects.filter(is_active=True)[:4],
        "meta_title": "Contact MarkSense — Let's talk about your operations",
        "meta_description": (
            "Speak with MarkSense specialists about energy management, predictive "
            "maintenance, pipeline integrity, perimeter security or telecom solutions."
        ),
    }
    return render(request, "website/contact.html", context)


def _notify_team(contact_message):
    site = SiteSettings.objects.first()
    recipient = site.email if site else "hello@marksense.io"
    try:
        send_mail(
            subject=f"New website enquiry: {contact_message.get_interest_display()}",
            message=(
                f"Name: {contact_message.name}\n"
                f"Email: {contact_message.email}\n"
                f"Phone: {contact_message.phone}\n"
                f"Company: {contact_message.company}\n"
                f"Interest: {contact_message.get_interest_display()}\n\n"
                f"{contact_message.message}"
            ),
            from_email=django_settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient],
            fail_silently=True,
        )
    except Exception:
        pass


@require_POST
def newsletter_subscribe(request):
    form = NewsletterForm(request.POST)
    redirect_to = request.META.get("HTTP_REFERER") or reverse("website:home")
    if not url_has_allowed_host_and_scheme(
        redirect_to, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        redirect_to = reverse("website:home")

    if form.is_valid():
        email = form.cleaned_data["email"].lower()
        subscriber, created = NewsletterSubscriber.objects.get_or_create(
            email=email, defaults={"is_active": True}
        )
        if not created and not subscriber.is_active:
            subscriber.is_active = True
            subscriber.save(update_fields=["is_active"])
        if created:
            messages.success(request, "You're on the list. Welcome to the MarkSense field notes.")
        else:
            messages.info(request, "You're already subscribed — thank you for following along.")
    else:
        messages.error(request, "Please enter a valid email address.")
    return HttpResponseRedirect(redirect_to)


def privacy(request):
    return render(
        request,
        "website/privacy.html",
        {
            **_base_context(),
            "meta_title": "Privacy policy — MarkSense",
            "meta_description": "How MarkSense collects, uses and protects your information.",
        },
    )


def terms(request):
    return render(
        request,
        "website/terms.html",
        {
            **_base_context(),
            "meta_title": "Terms of use — MarkSense",
            "meta_description": "Terms and conditions for using the MarkSense website.",
        },
    )


# ---------------------------------------------------------------------------
# Staff portal
# ---------------------------------------------------------------------------


def staff_login(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect("website:staff_dashboard")

    if request.method == "POST":
        form = StaffAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if not user.is_staff:
                form.add_error(
                    None, "This portal is reserved for MarkSense staff accounts."
                )
            else:
                login(request, user)
                messages.success(request, f"Welcome back, {user.get_short_name() or user.username}.")
                next_url = request.GET.get("next") or request.POST.get("next")
                if next_url and url_has_allowed_host_and_scheme(
                    next_url,
                    allowed_hosts={request.get_host()},
                    require_https=request.is_secure(),
                ):
                    return redirect(next_url)
                return redirect("website:staff_dashboard")
    else:
        form = StaffAuthenticationForm(request)
    return render(request, "staff/login.html", {"form": form})


@staff_member_required(login_url="website:staff_login")
def staff_dashboard(request):
    unread = ContactMessage.objects.filter(is_read=False, is_archived=False)
    site = SiteSettings.objects.first()
    social_count = (
        sum(1 for url in (site.linkedin_url, site.x_url, site.youtube_url, site.facebook_url) if url)
        if site
        else 0
    )
    context = {
        "site": site,
        "unread_count": unread.count(),
        "total_messages": ContactMessage.objects.count(),
        "subscriber_count": NewsletterSubscriber.objects.filter(is_active=True).count(),
        "solution_count": Solution.objects.count(),
        "category_count": SolutionCategory.objects.count(),
        "service_count": Service.objects.count(),
        "page_header_count": PageHeader.objects.count(),
        "social_count": social_count,
        "recent_messages": ContactMessage.objects.all()[:6],
        "unread_messages": unread[:5],
        "hero": HeroSection.objects.first(),
        "recent_solutions": Solution.objects.select_related("category").order_by(
            "-updated_at"
        )[:5],
    }
    return render(request, "staff/dashboard.html", context)


@staff_member_required(login_url="website:staff_login")
@require_POST
def staff_logout(request):
    logout(request)
    messages.info(request, "You have been signed out of the staff portal.")
    return redirect("website:home")
