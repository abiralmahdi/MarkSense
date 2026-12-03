from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

admin.site.site_header = "MarkSense Content Studio"
admin.site.site_title = "MarkSense Content Studio"
admin.site.index_title = "Manage your website"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("website.urls")),
]

# Serve uploaded media in development and production. On PythonAnywhere the
# Web tab has no /media/ mapping, so Django handles it directly.
urlpatterns += [
    re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}),
]
