from django.db import models
from django.utils.text import slugify


class Destination(models.Model):
    name = models.CharField(max_length=120)
    country = models.CharField(max_length=120, blank=True)
    short_tagline = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)
    hero_image = models.ImageField(upload_to="destinations/", blank=True, null=True)
    is_featured = models.BooleanField(default=False)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.country})" if self.country else self.name


class Package(models.Model):
    LUXURY_LEVEL_CHOICES = [
        ("standard", "Standard"),
        ("premium", "Premium"),
        ("ultra", "Ultra Luxury"),
    ]

    destination = models.ForeignKey(
        Destination, on_delete=models.CASCADE, related_name="packages"
    )
    title = models.CharField(max_length=200)
    subtitle = models.CharField(max_length=250, blank=True)
    summary = models.TextField(help_text="Short marketing copy for cards.")
    description = models.TextField(help_text="Full itinerary / inclusions.")
    duration_nights = models.PositiveIntegerField(default=3)
    base_price = models.DecimalField(max_digits=10, decimal_places=2)
    luxury_level = models.CharField(
        max_length=20, choices=LUXURY_LEVEL_CHOICES, default="premium"
    )
    main_image = models.ImageField(upload_to="packages/main/", blank=True, null=True)
    is_featured = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-is_featured", "destination__name", "title"]

    def __str__(self):
        return self.title

    @property
    def from_price_display(self):
        return f"₹{int(self.base_price):,}"


class PackageDate(models.Model):
    STATUS_CHOICES = [
        ("open", "Open for booking"),
        ("filling_fast", "Filling fast"),
        ("closed", "Closed / Waitlist"),
    ]
    package = models.ForeignKey(
        Package, on_delete=models.CASCADE, related_name="dates"
    )
    start_date = models.DateField()
    end_date = models.DateField()
    available_seats = models.PositiveIntegerField(default=20)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="open")

    class Meta:
        ordering = ["start_date"]

    def __str__(self):
        return f"{self.package.title} ({self.start_date} - {self.end_date})"


class PackageImage(models.Model):
    package = models.ForeignKey(
        Package, on_delete=models.CASCADE, related_name="images"
    )
    image = models.ImageField(upload_to="packages/gallery/")
    caption = models.CharField(max_length=150, blank=True)
    is_cover = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return f"Image for {self.package.title}"


class Review(models.Model):
    package = models.ForeignKey(
        Package, on_delete=models.CASCADE, related_name="reviews"
    )
    name = models.CharField(max_length=120)
    rating = models.PositiveIntegerField(default=5)  # 1–5
    title = models.CharField(max_length=200, blank=True)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.package.title} – {self.name} ({self.rating}★)"


class Booking(models.Model):
    STATUS_CHOICES = [
        ("new", "New enquiry"),
        ("in_progress", "In progress"),
        ("confirmed", "Confirmed"),
        ("cancelled", "Cancelled"),
    ]
    package = models.ForeignKey(
        Package, on_delete=models.CASCADE, related_name="bookings"
    )
    travel_date = models.ForeignKey(
        PackageDate,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="bookings",
    )
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    travellers = models.PositiveIntegerField(default=2)
    special_requests = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.full_name} – {self.package.title}"


class Testimonial(models.Model):
    name = models.CharField(max_length=120)
    location = models.CharField(max_length=120, blank=True)
    quote = models.TextField()
    rating = models.PositiveIntegerField(default=5)
    photo = models.ImageField(upload_to="testimonials/", blank=True, null=True)
    show_on_home = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name


class ContactMessage(models.Model):
    """Store contact form submissions"""
    name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    subject = models.CharField(max_length=200, blank=True)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} - {self.subject or 'No Subject'}"


class Enquiry(models.Model):
    """Store quick enquiry form submissions"""
    BUDGET_CHOICES = [
        ("budget", "Budget (Under ₹20,000/person)"),
        ("standard", "Standard (₹20,000 - ₹50,000/person)"),
        ("premium", "Premium (₹50,000 - ₹1,00,000/person)"),
        ("luxury", "Luxury (Above ₹1,00,000/person)"),
    ]
    DURATION_CHOICES = [
        ("2-3", "2-3 Nights"),
        ("4-5", "4-5 Nights"),
        ("6-7", "6-7 Nights"),
        ("8+", "8+ Nights"),
    ]
    STATUS_CHOICES = [
        ("new", "New"),
        ("contacted", "Contacted"),
        ("converted", "Converted to Booking"),
        ("closed", "Closed"),
    ]

    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    travelers = models.PositiveIntegerField(default=2)
    destination = models.ForeignKey(
        Destination, on_delete=models.SET_NULL, null=True, blank=True, related_name="enquiries"
    )
    destination_other = models.CharField(max_length=200, blank=True, help_text="If destination not in list")
    travel_date = models.DateField(null=True, blank=True)
    budget = models.CharField(max_length=20, choices=BUDGET_CHOICES, blank=True)
    duration = models.CharField(max_length=10, choices=DURATION_CHOICES, blank=True)
    message = models.TextField(blank=True, help_text="Special requirements or questions")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    notes = models.TextField(blank=True, help_text="Internal notes for follow-up")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Enquiries"

    def __str__(self):
        return f"{self.full_name} - {self.destination or self.destination_other or 'No Destination'}"


class SiteSettings(models.Model):
    """Store site-wide settings and content"""
    site_name = models.CharField(max_length=100, default="Angel Tours & Travels")
    tagline = models.CharField(max_length=200, default="Premium Tours & Holidays")
    phone = models.CharField(max_length=30, default="+91 7510477037")
    email = models.EmailField(default="amalkrish58@gmail.com")
    whatsapp = models.CharField(max_length=30, default="917510477037")
    address = models.TextField(default="Kerala, India")
    
    # Hero Section
    hero_title = models.CharField(max_length=200, default="Discover Your Perfect Holiday With Us")
    hero_subtitle = models.TextField(default="From handpicked boutique stays to private transfers, we craft every journey like a luxury vacation.")
    hero_image = models.ImageField(upload_to="site/", blank=True, null=True, help_text="Background image for hero section")
    
    # Social Links
    facebook_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    youtube_url = models.URLField(blank=True)
    twitter_url = models.URLField(blank=True)
    
    # Stats
    stat_packages = models.CharField(max_length=20, default="100+")
    stat_customers = models.CharField(max_length=20, default="500+")
    stat_destinations = models.CharField(max_length=20, default="50+")
    
    # About
    about_short = models.TextField(blank=True, help_text="Short description for footer")
    
    class Meta:
        verbose_name = "Site Settings"
        verbose_name_plural = "Site Settings"

    def __str__(self):
        return self.site_name

    def save(self, *args, **kwargs):
        # Ensure only one instance exists
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def get_settings(cls):
        obj, created = cls.objects.get_or_create(pk=1)
        return obj
