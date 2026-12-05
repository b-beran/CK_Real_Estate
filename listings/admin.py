
from django.contrib import admin
from django import forms
from .models import (
    Profile,
    PropertyType,
    Neighborhood,
    PropertyStatus,
    Property,
    PropertyPhoto,
    Feature,
    PropertyFeature,
    PriceRange,
    SearchLog,
    ResourceCategory,
    LocalResource,
)

# Register all models
admin.site.register(PropertyType)
admin.site.register(Neighborhood)
admin.site.register(PropertyStatus)
admin.site.register(Property)
admin.site.register(PropertyPhoto)
admin.site.register(Feature)
admin.site.register(PropertyFeature)
admin.site.register(PriceRange)
admin.site.register(SearchLog)
admin.site.register(ResourceCategory)


class ProfileAdminForm(forms.ModelForm):
    portrait_upload = forms.ImageField(
        required=False,
        label="Upload Realtor Photograph"
    )

    class Meta:
        model = Profile
        exclude = ["profile_portrait_image"]

    def save(self, commit=True):
        profile = super().save(commit=False)

        uploaded_image = self.cleaned_data.get("portrait_upload")

        if uploaded_image:
            profile.profile_portrait_image = uploaded_image.read()

        if commit:
            profile.save()

        return profile
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    form = ProfileAdminForm

class LocalResourceForm(forms.ModelForm):
    upload_image = forms.ImageField(required=False)

    class Meta:
        model = LocalResource
        exclude = ['local_resource_image']

    def save(self, commit=True):
        obj = super().save(commit=False)

        if self.cleaned_data.get('upload_image'):
            obj.local_resource_image = self.cleaned_data['upload_image'].read()

        if commit:
            obj.save()

        return obj


@admin.register(LocalResource)
class LocalResourceAdmin(admin.ModelAdmin):
    form = LocalResourceForm
