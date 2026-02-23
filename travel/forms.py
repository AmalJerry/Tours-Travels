from django import forms
from .models import Booking, Review, PackageDate


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["full_name", "email", "phone", "travellers", "travel_date", "special_requests"]
        widgets = {
            "special_requests": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        # limit travel_date choices to open dates passed in via kwargs.pop("dates")
        dates_qs = kwargs.pop("dates_qs", None)
        super().__init__(*args, **kwargs)
        if dates_qs is not None:
            self.fields["travel_date"].queryset = dates_qs


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["name", "rating", "title", "comment"]
        widgets = {
            "comment": forms.Textarea(attrs={"rows": 3}),
        }
    def clean_rating(self):
        rating = self.cleaned_data.get("rating")
        if rating < 1 or rating > 5:
            raise forms.ValidationError("Rating must be between 1 and 5.")
        return rating