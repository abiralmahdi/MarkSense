from django.urls import path

from . import views

app_name = "website"

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("solutions/", views.solutions, name="solutions"),
    path("solutions/<slug:slug>/", views.solution_detail, name="solution_detail"),
    path("services/", views.services, name="services"),
    path("contact/", views.contact, name="contact"),
    path("newsletter/subscribe/", views.newsletter_subscribe, name="newsletter_subscribe"),
    path("privacy/", views.privacy, name="privacy"),
    path("terms/", views.terms, name="terms"),
    path("staff/login/", views.staff_login, name="staff_login"),
    path("staff/", views.staff_dashboard, name="staff_dashboard"),
    path("staff/logout/", views.staff_logout, name="staff_logout"),
]
