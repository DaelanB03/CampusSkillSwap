from django import forms

from .models import BookingRequest, Review, Skill


class StyledModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs['class'] = 'form-check-input'
            elif isinstance(widget, (forms.Select, forms.SelectDateWidget, forms.DateInput)):
                widget.attrs['class'] = 'form-select'
            else:
                widget.attrs['class'] = 'form-control'


class SkillForm(StyledModelForm):
    class Meta:
        model = Skill
        fields = [
            'title',
            'description',
            'category',
            'is_free',
            'price',
            'contact_preference',
            'availability_status',
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def clean(self):
        # This matches the rule from the model and gives a friendly form error.
        cleaned_data = super().clean()
        is_free = cleaned_data.get('is_free')
        price = cleaned_data.get('price')

        if is_free:
            cleaned_data['price'] = None
        elif price is None:
            self.add_error('price', 'Enter a price or check the free option.')

        return cleaned_data


class ReviewForm(StyledModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 3}),
        }


class BookingRequestForm(StyledModelForm):
    class Meta:
        model = BookingRequest
        fields = ['preferred_date', 'message']
        widgets = {
            'preferred_date': forms.DateInput(attrs={'type': 'date'}),
            'message': forms.Textarea(attrs={'rows': 3}),
        }
