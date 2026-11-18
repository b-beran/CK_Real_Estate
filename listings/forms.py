from .models import Property
from django import forms

class PropertyForm(forms.ModelForm):
    class Meta:
        model = Property

        fields = [
            'property_type',
            'neighborhood',
            'property_status',
            'property_address',
            'property_price',
            'property_description',
            'property_bedrooms',
            'property_bathrooms',
            'property_garage_spaces',
            'property_listed_date',
            'property_is_featured',
        ]

        widgets = {
            'property_listed_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
            'property_description': forms.Textarea(
                attrs={'rows': 4}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field_name, field in self.fields.items():
            if field_name == 'property_is_featured':
                field.widget.attrs['class'] = 'form-check-input'

            elif field_name in [
                'property_type',
                'neighborhood',
                'property_status'
            ]:
                field.widget.attrs['class'] = 'form-select'

            else:
                field.widget.attrs['class'] = 'form-control'


class MultiplePhotoInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultiplePhotoField(forms.FileField):
    def clean(self, data, initial=None):
        if not data:
            return []

        if isinstance(data, (list, tuple)):
            files = data
        else:
            files = [data]

        return [
            super(MultiplePhotoField, self).clean(file, initial)
            for file in files
        ]


class PropertyPhotoUploadForm(forms.Form):
    photos = MultiplePhotoField(
        widget=MultiplePhotoInput(
            attrs={
                'accept': 'image/jpeg,image/png,image/webp',
                'class': 'form-control'
            }
        ),
        required=False,
        label='Pictures'
    )

    def clean_photos(self):
        photos = self.cleaned_data['photos']

        if len(photos) > 10:
            raise forms.ValidationError(
                'You can upload a maximum of 10 photos.'
            )

        for photo in photos:
            if photo.size > 5 * 1024 * 1024:
                raise forms.ValidationError(
                    'Each photo must be 5 MB or smaller.'
                )

            if photo.content_type not in (
                'image/jpeg',
                'image/png',
                'image/webp'
            ):
                raise forms.ValidationError(
                    'Only JPEG, PNG, and WebP images are allowed.'
                )

        return photos
