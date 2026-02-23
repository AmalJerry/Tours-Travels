from django.urls import path
from . import views

app_name = "travel"

urlpatterns = [
    # Home
    path("", views.HomeView.as_view(), name="home"),

    # Packages
    path("packages/", views.PackageListView.as_view(), name="package_list"),
    path("packages/<int:pk>/", views.PackageDetailView.as_view(), name="package_detail"),
    path("packages/<int:pk>/book/", views.create_booking, name="create_booking"),
    path("packages/<int:pk>/review/", views.submit_review, name="submit_review"),

    # New Pages
    path("about/", views.AboutView.as_view(), name="about"),
    path("contact/", views.ContactView.as_view(), name="contact"),
    path("contact/submit/", views.contact_submit, name="contact_submit"),
    path("enquiry/", views.EnquiryView.as_view(), name="enquiry"),
    path("enquiry/submit/", views.enquiry_submit, name="enquiry_submit"),
    path("reviews/", views.ReviewsView.as_view(), name="reviews"),

    # API for availability calendar
    path(
        "api/packages/<int:pk>/dates/",
        views.package_dates_json,
        name="package_dates_json",
    ),
]
