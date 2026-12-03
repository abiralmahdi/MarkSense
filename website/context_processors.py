from django.db.utils import OperationalError, ProgrammingError

from .models import ContactMessage, SiteSettings, SolutionCategory


def site_context(request):
    """Brand, navigation and staff-badge data shared by every page."""
    site = None
    categories = []
    unread_messages = 0
    try:
        site = SiteSettings.objects.first()
        categories = list(SolutionCategory.objects.filter(is_future=False))
        if request.user.is_authenticated and request.user.is_staff:
            unread_messages = ContactMessage.objects.filter(
                is_read=False, is_archived=False
            ).count()
    except (OperationalError, ProgrammingError):
        # The database may not be migrated yet (for example during collectstatic).
        pass
    return {
        "site": site,
        "nav_categories": categories,
        "current_year": 2026,
        "staff_portal_url": "/staff/",
        "unread_messages": unread_messages,
    }
