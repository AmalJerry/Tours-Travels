from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import TemplateView, ListView, DetailView
from django.http import JsonResponse
from django.db.models import Avg, Count
from django.contrib import messages

from .models import (
    Destination, Package, PackageDate, PackageImage,
    Review, Booking, Testimonial, ContactMessage, Enquiry, SiteSettings
)
from .forms import BookingForm, ReviewForm


def get_site_settings():
    """Helper function to get site settings"""
    return SiteSettings.get_settings()


class HomeView(TemplateView):
    template_name = "travel/home.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["featured_destinations"] = Destination.objects.filter(is_featured=True)[:6]
        ctx["featured_packages"] = (
            Package.objects.filter(is_active=True, is_featured=True)
            .select_related("destination")
            .prefetch_related("images")
        )[:6]
        ctx["testimonials"] = Testimonial.objects.filter(show_on_home=True)[:6]
        ctx["settings"] = get_site_settings()
        return ctx


class PackageListView(ListView):
    model = Package
    template_name = "travel/package_list.html"
    context_object_name = "packages"
    paginate_by = 9

    def get_queryset(self):
        qs = (
            Package.objects.filter(is_active=True)
            .select_related("destination")
            .prefetch_related("images")
        )
        dest = self.request.GET.get("destination")
        luxury = self.request.GET.get("luxury")
        sort = self.request.GET.get("sort")
        
        if dest:
            qs = qs.filter(destination_id=dest)
        if luxury:
            qs = qs.filter(luxury_level=luxury)
        
        # Sorting
        if sort == "price_low":
            qs = qs.order_by("base_price")
        elif sort == "price_high":
            qs = qs.order_by("-base_price")
        
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["destinations"] = Destination.objects.all()
        ctx["luxury_choices"] = Package.LUXURY_LEVEL_CHOICES
        return ctx


class PackageDetailView(DetailView):
    model = Package
    template_name = "travel/package_detail.html"
    context_object_name = "package"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        package = self.object
        ctx["gallery"] = package.images.all()
        ctx["dates"] = package.dates.all()
        ctx["reviews"] = package.reviews.filter(is_approved=True)
        ctx["avg_rating"] = package.reviews.filter(is_approved=True).aggregate(
            avg=Avg("rating"), count=Count("id")
        )
        ctx["booking_form"] = BookingForm(dates_qs=package.dates.filter(status="open"))
        ctx["review_form"] = ReviewForm()
        return ctx


class AboutView(TemplateView):
    template_name = "travel/about.html"


class ContactView(TemplateView):
    template_name = "travel/contact.html"


class EnquiryView(TemplateView):
    template_name = "travel/enquiry.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["destinations"] = Destination.objects.all()
        return ctx


class ReviewsView(ListView):
    model = Testimonial
    template_name = "travel/reviews.html"
    context_object_name = "testimonials"
    paginate_by = 12

    def get_queryset(self):
        return Testimonial.objects.all().order_by("-created_at")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["package_reviews"] = Review.objects.filter(is_approved=True).select_related("package")[:10]
        return ctx


def create_booking(request, pk):
    package = get_object_or_404(Package, pk=pk, is_active=True)
    if request.method == "POST":
        form = BookingForm(request.POST, dates_qs=package.dates.filter(status="open"))
        if form.is_valid():
            booking = form.save(commit=False)
            booking.package = package
            booking.save()
            messages.success(request, "Thank you! Our team will contact you shortly.")
        else:
            messages.error(request, "Please correct the errors in the booking form.")
    return redirect("travel:package_detail", pk=package.pk)


def submit_review(request, pk):
    package = get_object_or_404(Package, pk=pk, is_active=True)
    if request.method == "POST":
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.package = package
            review.is_approved = False
            review.save()
            messages.success(request, "Thank you for your review! It will appear after moderation.")
        else:
            messages.error(request, "Please correct the errors in the review form.")
    return redirect("travel:package_detail", pk=package.pk)


def contact_submit(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()
        phone = request.POST.get("phone", "").strip()
        subject = request.POST.get("subject", "").strip()
        message = request.POST.get("message", "").strip()
        
        if name and email and message:
            ContactMessage.objects.create(
                name=name,
                email=email,
                phone=phone,
                subject=subject,
                message=message
            )
            messages.success(request, "Thank you for your message! We'll get back to you soon.")
        else:
            messages.error(request, "Please fill in all required fields.")
    return redirect("travel:contact")


def enquiry_submit(request):
    if request.method == "POST":
        full_name = request.POST.get("full_name", "").strip()
        email = request.POST.get("email", "").strip()
        phone = request.POST.get("phone", "").strip()
        travelers = request.POST.get("travelers", 2)
        destination_id = request.POST.get("destination", "")
        travel_date = request.POST.get("travel_date", "") or None
        budget = request.POST.get("budget", "")
        duration = request.POST.get("duration", "")
        message = request.POST.get("message", "").strip()
        
        if full_name and email and phone:
            destination = None
            if destination_id and destination_id != "other":
                try:
                    destination = Destination.objects.get(pk=destination_id)
                except Destination.DoesNotExist:
                    pass
            
            Enquiry.objects.create(
                full_name=full_name,
                email=email,
                phone=phone,
                travelers=int(travelers) if travelers else 2,
                destination=destination,
                travel_date=travel_date if travel_date else None,
                budget=budget,
                duration=duration,
                message=message
            )
            messages.success(
                request, 
                f"Thank you, {full_name}! Our travel expert will contact you within 24 hours with the best options for your journey."
            )
        else:
            messages.error(request, "Please fill in all required fields.")
    return redirect("travel:enquiry")


def package_dates_json(request, pk):
    package = get_object_or_404(Package, pk=pk, is_active=True)
    data = [
        {
            "id": d.id,
            "start": d.start_date.isoformat(),
            "end": d.end_date.isoformat(),
            "status": d.status,
            "available_seats": d.available_seats,
        }
        for d in package.dates.all()
    ]
    return JsonResponse({"dates": data})
