from django import forms
from .models import Review, Course

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ["course", "rating", "comment", "display_name"]
        widgets = {
            "comment": forms.Textarea(attrs={
                "maxlength": 3500,
                "rows": 6,
                "placeholder": "Cuéntame qué te pareció el curso (máx. 3500 caracteres)..."
            }),
            "display_name": forms.TextInput(attrs={
                "placeholder": "Opcional (puedes dejarlo vacío)"
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["course"].queryset = Course.objects.filter(is_active=True).order_by("name")
        self.fields["rating"].widget = forms.HiddenInput()
