from django.contrib import admin
from .models import (
    Destination, Package, PackageDate, PackageImage,
    Review, Booking, Testimonial, ContactMessage, Enquiry, SiteSettings
)


class PackageImageInline(admin.TabularInline):
    model = PackageImage
    extra = 1


class PackageDateInline(admin.TabularInline):
    model = PackageDate
    extra = 1


@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    list_display = ("name", "country", "is_featured")
    list_filter = ("country", "is_featured")
    search_fields = ("name", "country")


@admin.register(Package)
class PackageAdmin(admin.ModelAdmin):
    list_display = ("title", "destination", "duration_nights", "base_price", "is_featured", "is_active")
    list_filter = ("destination", "luxury_level", "is_featured", "is_active")
    search_fields = ("title", "destination__name")
    inlines = [PackageDateInline, PackageImageInline]


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("package", "name", "rating", "is_approved", "created_at")
    list_filter = ("rating", "is_approved", "package")
    search_fields = ("name", "package__title")
    ordering = ("-created_at",)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("package", "full_name", "phone", "travellers", "status", "created_at")
    list_filter = ("status", "package")
    search_fields = ("full_name", "email", "phone")
    readonly_fields = ("created_at",)


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ("name", "location", "rating", "show_on_home")
    list_filter = ("rating", "show_on_home")
    search_fields = ("name", "location")
    ordering = ("-created_at",)


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "subject", "is_read", "created_at")
    list_filter = ("is_read", "created_at")
    search_fields = ("name", "email", "subject", "message")
    readonly_fields = ("created_at",)
    ordering = ("-created_at",)
    
    def mark_as_read(self, request, queryset):
        queryset.update(is_read=True)
    mark_as_read.short_description = "Mark selected messages as read"
    
    actions = ["mark_as_read"]


@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ("full_name", "phone", "destination", "travel_date", "budget", "status", "created_at")
    list_filter = ("status", "budget", "duration", "destination", "created_at")
    search_fields = ("full_name", "email", "phone", "message")
    readonly_fields = ("created_at", "updated_at")
    ordering = ("-created_at",)
    fieldsets = (
        ("Customer Info", {
            "fields": ("full_name", "email", "phone", "travelers")
        }),
        ("Trip Details", {
            "fields": ("destination", "destination_other", "travel_date", "budget", "duration", "message")
        }),
        ("Status & Notes", {
            "fields": ("status", "notes")
        }),
        ("Timestamps", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",)
        }),
    )


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Basic Info", {
            "fields": ("site_name", "tagline", "phone", "email", "whatsapp", "address")
        }),
        ("Hero Section", {
            "fields": ("hero_title", "hero_subtitle", "hero_image")
        }),
        ("Social Media", {
            "fields": ("facebook_url", "instagram_url", "youtube_url", "twitter_url")
        }),
        ("Statistics", {
            "fields": ("stat_packages", "stat_customers", "stat_destinations")
        }),
        ("About", {
            "fields": ("about_short",)
        }),
    )
    
    def has_add_permission(self, request):
        # Only allow one instance
        return not SiteSettings.objects.exists()
    
    def has_delete_permission(self, request, obj=None):
        return False