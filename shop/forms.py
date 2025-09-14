from django import forms
from django.forms import ModelForm
from .models import Review

class ReviewForm(ModelForm):
    """Form for submitting product reviews"""
    rating = forms.ChoiceField(
        choices=Review.RATING_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'star-rating'}),
        required=True,
        label='Your Rating'
    )
    
    class Meta:
        model = Review
        fields = ['name', 'email', 'rating', 'title', 'comment']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your Name',
                'required': True
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Your Email',
                'required': True
            }),
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Review Title (optional)'
            }),
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Share your experience with this product...',
                'required': True
            }),
        }
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        self.product = kwargs.pop('product', None)
        super().__init__(*args, **kwargs)
        
        # Pre-fill name and email for authenticated users
        if self.user and self.user.is_authenticated:
            self.fields['name'].initial = f"{self.user.first_name} {self.user.last_name}".strip() or self.user.username
            self.fields['email'].initial = self.user.email
            self.fields['name'].widget.attrs['readonly'] = True
            self.fields['email'].widget.attrs['readonly'] = True
    
    def save(self, commit=True):
        review = super().save(commit=False)
        if self.user and self.user.is_authenticated:
            review.user = self.user
        if self.product:
            review.product = self.product
        if commit:
            review.save()
        return review
