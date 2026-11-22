from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from .forms import PropertyPhotoUploadForm, PropertyForm, ProfileEditForm
from django.http import HttpResponse, Http404
from PIL import Image, UnidentifiedImageError
from .models import PropertyPhoto, Property, Profile
from django.contrib import messages
from django.db import transaction
import warnings
import io
from django.shortcuts import render


def home(request):
    return render(request, 'listings/home.html', {})


def property_list(request):
    properties = (
        Property.objects
        .filter(property_removed_date__isnull=True)
        .select_related(
            'property_type',
            'neighborhood',
            'property_status'
        )
        .order_by('-property_listed_date')
    )

    return render(request, 'listings/property_list.html', {
        'properties': properties
    })

@staff_member_required
def add_listing(request):
    if request.method == 'POST':
        form = PropertyForm(request.POST)
        photo_form = PropertyPhotoUploadForm(
            request.POST,
            request.FILES
        )

        if form.is_valid() and photo_form.is_valid():
            photos = photo_form.cleaned_data['photos']

            with transaction.atomic():
                property = form.save()

                for index, photo in enumerate(photos, start=1):
                    PropertyPhoto.objects.create(
                        property=property,
                        property_photo_image=photo.read(),
                        property_photo_order=index
                    )

            return redirect('property_list')
    else:
        form = PropertyForm()
        photo_form = PropertyPhotoUploadForm()

    return render(request, 'listings/add_listing.html', {
        'form': form,
        'photo_form': photo_form
    }) 

@staff_member_required
def update_listing(request, property_id):
    property = get_object_or_404(
        Property,
        property_id=property_id
    )

    if request.method == 'POST':
        form = PropertyForm(request.POST, instance=property)

        if form.is_valid():
            form.save()
            return redirect('manage_listings')
    else:
        form = PropertyForm(instance=property)

    return render(request, 'listings/update_listing.html', {
        'form': form,
        'property': property
    })

def property_photo(request, photo_id):
    photo = get_object_or_404(
        PropertyPhoto,
        property_photo_id=photo_id,
        property__property_removed_date__isnull=True
    )

    image_bytes = bytes(photo.property_photo_image)

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)

            with Image.open(io.BytesIO(image_bytes)) as image:
                image.verify()
                image_format = image.format

    except (
        UnidentifiedImageError,
        OSError,
        ValueError,
        Image.DecompressionBombWarning,
        Image.DecompressionBombError
    ):
        raise Http404("Invalid property photo")

    content_types = {
        'JPEG': 'image/jpeg',
        'PNG': 'image/png',
        'WEBP': 'image/webp'
    }

    content_type = content_types.get(image_format)

    if content_type is None:
        raise Http404("Unsupported image format")

    return HttpResponse(
        image_bytes,
        content_type=content_type
    )

@staff_member_required
def manage_listings(request):
    properties = (
        Property.objects
        .select_related('property_status')
        .order_by('-property_listed_date')
    )

    return render(request, 'listings/manage_listings.html', {
        'properties': properties
    })
def realtor_profile(request):
    profile = Profile.objects.filter(
        profile_first_name="Carlos",
        profile_last_name="Kosala"
    ).first()

    return render(
        request,
        "listings/realtor_profile.html",
        {"profile": profile}
    )
def realtor_photo(request, profile_id):
    profile = get_object_or_404(Profile, pk=profile_id)

    if not profile.profile_portrait_image:
        raise Http404("Photograph not available")

    image_data = bytes(profile.profile_portrait_image)

    # Detect supported image formats
    if image_data.startswith(b"\xff\xd8\xff"):
        content_type = "image/jpeg"
    elif image_data.startswith(b"\x89PNG\r\n\x1a\n"):
        content_type = "image/png"
    elif image_data.startswith(b"RIFF") and image_data[8:12] == b"WEBP":
        content_type = "image/webp"
    else:
        raise Http404("Unsupported image format")

    return HttpResponse(image_data, content_type=content_type)

@login_required
@user_passes_test(lambda user: user.is_staff)
def edit_realtor_profile(request):

    profile = Profile.objects.filter(
        profile_first_name="Carlos",
        profile_last_name="Kosala"
    ).first()

    if profile is None:
        return redirect('realtor_profile')

    if request.method == 'POST':
        form = ProfileEditForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if form.is_valid():
            form.save()
            return redirect('realtor_profile')

    else:
        form = ProfileEditForm(instance=profile)

    return render(
        request,
        'listings/edit_realtor_profile.html',
        {'form': form, 'profile': profile}
    )