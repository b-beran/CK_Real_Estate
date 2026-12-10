from .models import Property, Profile, Feature
from django import forms
import re
class PropertyForm(forms.ModelForm):
    features = forms.ModelMultipleChoiceField(
    queryset=Feature.objects.all().order_by('feature_name'),
    widget=forms.CheckboxSelectMultiple,
    required=False,
    label='Property Features'
)
    class Meta:
        model = Property

        fields = [
            'property_type',
            'neighborhood',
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
            if field_name == 'features':
                field.widget.attrs['class'] = 'form-check-input'

            elif field_name == 'property_is_featured':
                field.widget.attrs['class'] = 'form-check-input'

            elif field_name in [
                'property_type',
                'neighborhood'

            ]:
                field.widget.attrs['class'] = 'form-select'

            else:
                field.widget.attrs['class'] = 'form-control'

                if self.instance.pk:
                    self.fields['features'].initial = Feature.objects.filter(
                        propertyfeature__property=self.instance
                    )
        for field_name, field in self.fields.items():
            if field_name in self.errors:
                field.widget.attrs['class'] += ' is-invalid'

    def clean_property_price(self):
        price = self.cleaned_data['property_price']

        if price <= 0:
            raise forms.ValidationError(
                "Property price must be greater than zero."
            )

        return price

    def clean_property_bedrooms(self):
        bedrooms = self.cleaned_data['property_bedrooms']

        if bedrooms < 0:
            raise forms.ValidationError(
                "Bedrooms cannot be negative."
            )

        return bedrooms

    def clean_property_bathrooms(self):
        bathrooms = self.cleaned_data['property_bathrooms']

        if bathrooms < 0:
            raise forms.ValidationError(
                "Bathrooms cannot be negative."
            )

        return bathrooms

    def clean_property_garage_spaces(self):
        garage_spaces = self.cleaned_data['property_garage_spaces']

        if garage_spaces < 0:
            raise forms.ValidationError(
                "Garage spaces cannot be negative."
            )

        return garage_spaces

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

        if len(photos) < 4:
            raise forms.ValidationError(
            'Please upload at least 4 photos.'
        )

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

class ProfileEditForm(forms.ModelForm):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'

            if field_name in self.errors:
                field.widget.attrs['class'] += ' is-invalid'

    portrait_upload = forms.ImageField(
        required=False,
        label="Upload New Photograph"
    )
    class Meta:
        model = Profile

        fields = [
            'profile_biography',
            'profile_office_address',
            'profile_phone',
            'profile_email',
            'profile_website_url',
        ]

        labels = {
            'profile_first_name': 'First Name',
            'profile_last_name': 'Last Name',
            'profile_biography': 'Biography',
            'profile_office_address': 'Office Address',
            'profile_phone': 'Phone Number',
            'profile_email': 'Email Address',
            'profile_website_url': 'Website URL',
        }

        widgets = {
            'profile_biography': forms.Textarea(attrs={
                'rows': 5,
                'class': 'form-control'
            }),
        }

    def clean_profile_phone(self):
        phone = self.cleaned_data['profile_phone'].strip()

        if not re.fullmatch(r'[0-9]{3}-[0-9]{3}-[0-9]{4}', phone):
            raise forms.ValidationError(
                "Phone number must be in the format 402-555-1234."
            )

        return phone

    def clean_portrait_upload(self):
        photo = self.cleaned_data.get('portrait_upload')

        if photo:
            if photo.size > 2 * 1024 * 1024:
                raise forms.ValidationError(
                    "Photograph must be 2 MB or smaller."
                )

            if photo.image.format not in ('JPEG', 'PNG', 'WEBP'):
                raise forms.ValidationError(
                    "Only JPEG, PNG, and WebP images are allowed."
                )

        return photo

    def save(self, commit=True):
        profile = super().save(commit=False)

        uploaded_image = self.cleaned_data.get('portrait_upload')

        if uploaded_image:
            profile.profile_portrait_image = uploaded_image.read()

        if commit:
            profile.save()
            self.save_m2m()

        return profile

class ContactForm(forms.Form):
    sender_name = forms.CharField(
        max_length=150,
        required=True,
        label="Name"
    )

    sender_email = forms.EmailField(
        required=True,
        label="From"
    )

    message = forms.CharField(
        required=True,
        label="Message",
        widget=forms.Textarea(attrs={'rows': 5})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

class PropertyUpdateForm(forms.ModelForm):

    class Meta:
        model = Property
        fields = [
            'property_price',
            'property_status',
            'property_is_featured'
        ]

        labels = {
            'property_price': 'Property Price ($)',
            'property_status': 'Property Status',
            'property_is_featured': 'Featured Property'
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['property_price'].widget.attrs['class'] = 'form-control'
        self.fields['property_status'].widget.attrs['class'] = 'form-select'
        self.fields['property_is_featured'].widget.attrs['class'] = 'form-check-input'

    def clean_property_price(self):
        price = self.cleaned_data['property_price']

        if price <= 0:
            raise forms.ValidationError(
                "Property price must be greater than zero."
            )

        return price

    def clean(self):
        cleaned_data = super().clean()

        status = cleaned_data.get('property_status')
        is_featured = cleaned_data.get('property_is_featured')

        if status and status.property_status_name != 'Available' and is_featured:
            self.add_error(
                'property_is_featured',
                'Only Available properties can be featured.'
            )

        return cleaned_data