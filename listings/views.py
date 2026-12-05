from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required, user_passes_test
from django.shortcuts import render, redirect, get_object_or_404
from .forms import PropertyPhotoUploadForm, PropertyForm, ProfileEditForm, ContactForm
from django.http import HttpResponse, Http404
from PIL import Image, UnidentifiedImageError
from .models import PriceRange, PropertyPhoto, Property, Profile, PropertyFeature, LocalResource, SearchLog
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.utils import timezone
from django.db import transaction
import warnings
import io
from django.shortcuts import render
from django.core.mail import EmailMessage
from django.conf import settings
from django.core.mail import BadHeaderError
from smtplib import SMTPException
import calendar
from datetime import datetime
from django.db.models import Count
# fore printing report
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer,
    Table, TableStyle
)
# end print report imports






def home(request):
    featured_property = (
        Property.objects
        .filter(
            property_is_featured=True,
            property_removed_date__isnull=True
        )
        .select_related(
            'property_type',
            'neighborhood',
            'property_status'
        )
        .first()
    )
    return render(request, 'listings/home.html', {
        'featured_property': featured_property
    })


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
    price_ranges = PriceRange.objects.all().order_by(
        'price_range_minimum'
    )

    selected_price_range = request.GET.get('price_range', '')

    if selected_price_range:
        price_range = PriceRange.objects.filter(
            price_range_id=selected_price_range
        ).first() if selected_price_range.isdigit() else None

        if price_range:
            properties = properties.filter(
                property_price__gte=price_range.price_range_minimum,
                property_price__lte=price_range.price_range_maximum
            )

    return render(request, 'listings/property_list.html', {
        'properties': properties,
        'price_ranges': price_ranges,
        'selected_price_range': selected_price_range
    })

def property_detail(request, property_id):
    property = get_object_or_404(
        Property.objects
        .filter(property_removed_date__isnull=True)
        .select_related(
            'property_type',
            'neighborhood',
            'property_status'
        )
        .prefetch_related('photos'),
        property_id=property_id
    )

    photos = property.photos.all().order_by(
        'property_photo_order',
        'property_photo_id'
    )

    features = PropertyFeature.objects.filter(
        property=property
    ).select_related('feature').order_by(
        'feature__feature_name'
    )

    return render(request, 'listings/property_detail.html', {
        'property': property,
        'photos': photos,
        'features': features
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

                # Only one property can be featured at a time
                if property.property_is_featured:
                 Property.objects.filter(
                    property_is_featured=True
                ).exclude(
                    pk=property.pk
                ).update(
                    property_is_featured=False
                )

                 # Save selected property features
                for feature in form.cleaned_data['features']:
                    PropertyFeature.objects.create(
                        property=property,
                        feature=feature,
                        property_feature_value='Yes'
                    )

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
            with transaction.atomic():
                property = form.save()

                # Only one property can be featured at a time
                if property.property_is_featured:
                    Property.objects.filter(
                        property_is_featured=True
                    ).exclude(
                        pk=property.pk
                    ).update(
                        property_is_featured=False
                    )

                selected_features = form.cleaned_data['features']
                selected_ids = [
                    feature.pk for feature in selected_features
                ]

                # Remove features that were unchecked
                PropertyFeature.objects.filter(
                    property=property
                ).exclude(
                    feature_id__in=selected_ids
                ).delete()

                # Add newly selected features
                for feature in selected_features:
                    PropertyFeature.objects.get_or_create(
                        property=property,
                        feature=feature,
                        defaults={
                            'property_feature_value': 'Yes'
                        }
                    )

            return redirect('manage_listings')
    else:
        form = PropertyForm(instance=property)

    return render(request, 'listings/update_listing.html', {
        'form': form,
        'property': property
    })

@staff_member_required
@require_POST
def remove_listing(request, property_id):
    property = get_object_or_404(
        Property,
        property_id=property_id,
        property_removed_date__isnull=True
    )

    property.property_removed_date = timezone.localdate()
    property.property_is_featured = False

    property.save(update_fields=[
        'property_removed_date',
        'property_is_featured'
    ])

    return redirect('manage_listings')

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
        .filter(property_removed_date__isnull=True)
    )

    return render(request, 'listings/manage_listings.html', {
        'properties': properties
    })


def realtor_profile(request):
    profile = Profile.objects.filter(
        profile_first_name="Carlos",
        profile_last_name="Kosala"
    ).first()

    if request.method == 'POST':
        form = ContactForm(request.POST)

        if form.is_valid() and profile:
            sender_name = form.cleaned_data['sender_name']
            sender_email = form.cleaned_data['sender_email']
            message = form.cleaned_data['message']

            subject = f"CK Real Estate - Inquiry from {sender_name}"

            email_body = (
                f"Name: {sender_name}\n"
                f"Email: {sender_email}\n\n"
                f"Message:\n{message}"
            )

            email = EmailMessage(
                subject=subject,
                body=email_body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[profile.profile_email],
                reply_to=[sender_email]
            )

            try:
                email.send(fail_silently=False)

            except (SMTPException, OSError, BadHeaderError):
                messages.error(
                    request,
                    "Unable to send your email. Please try again later."
                )

            else:
                messages.success(
                    request,
                    "Your email has been sent successfully."
                )
                return redirect('realtor_profile')

    else:
        form = ContactForm()

    return render(
        request,
        "listings/realtor_profile.html",
        {
            "profile": profile,
            "form": form
        }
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

@staff_member_required(login_url='/listings/login/')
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

def omaha_events(request):
    resources = LocalResource.objects.filter(
        resource_category__resource_category_name='Events'
    ).order_by('local_resource_id')

    events = []

    for resource in resources:
        events.append({
            'name': resource.local_resource_name,
            'date': resource.local_resource_schedule,
            'location': resource.local_resource_location,
            'description': resource.local_resource_description,
            'url': resource.local_resource_url,
            'image': resource.local_resource_id if resource.local_resource_image else None,
        })

    return render(request, 'listings/omaha_events.html', {
        'events': events,
    })


def local_resource_image(request, resource_id):
    resource = get_object_or_404(LocalResource, pk=resource_id)

    if not resource.local_resource_image:
        raise Http404("Image not found")

    image_bytes = bytes(resource.local_resource_image)

    # Detect the image format from its file signature.
    if image_bytes.startswith(b'\x89PNG\r\n\x1a\n'):
        content_type = 'image/png'
    elif image_bytes.startswith(b'\xff\xd8\xff'):
        content_type = 'image/jpeg'
    elif image_bytes.startswith(b'RIFF') and image_bytes[8:12] == b'WEBP':
        content_type = 'image/webp'
    else:
        raise Http404("Unsupported image format")

    return HttpResponse(image_bytes, content_type=content_type)
@staff_member_required(login_url='/listings/login/')
def monthly_report(request):
    months = [
        (month, calendar.month_name[month])
        for month in range(1, 13)
    ]

    years = range(2025, datetime.now().year + 7)

    return render(request, 'listings/monthly_report.html', {
        'months': months,
        'years': years,
    })
@staff_member_required(login_url='/listings/login/')
def generate_report(request):
    month = request.GET.get('month')
    year = request.GET.get('year')

    # Validate selected month and year
    try:
        month = int(month)
        year = int(year)

        if not 1 <= month <= 12:
            raise ValueError

    except (TypeError, ValueError):
        return redirect('monthly_report')

    # Retrieve searches for the selected month and year
    searches = SearchLog.objects.filter(
        search_log_timestamp__month=month,
        search_log_timestamp__year=year
    )

    total_searches = searches.count()

    # Group searches by property type
    property_types = searches.values(
        'property_type__property_type_name'
    ).annotate(
        total=Count('search_log_id')
    ).order_by('-total')

    # Group searches by neighborhood
    neighborhoods = searches.values(
        'neighborhood__neighborhood_name'
    ).annotate(
        total=Count('search_log_id')
    ).order_by('-total')

    # Group searches by price range
    price_ranges = searches.values(
        'price_range__price_range_name'
    ).annotate(
        total=Count('search_log_id')
    ).order_by('-total')

    return render(request, 'listings/generated_report.html', {
        'month': calendar.month_name[month],
        'month_number': month,
        'year': year,
        'total_searches': total_searches,
        'property_types': property_types,
        'neighborhoods': neighborhoods,
        'price_ranges': price_ranges,
    })

@staff_member_required(login_url='/listings/login/')
def download_monthly_report(request):
    month = request.GET.get('month')
    year = request.GET.get('year')

    try:
        month = int(month)
        year = int(year)

        if not 1 <= month <= 12:
            raise ValueError

    except (TypeError, ValueError):
        return redirect('monthly_report')

    # Get searches for the selected month and year
    searches = SearchLog.objects.filter(
        search_log_timestamp__month=month,
        search_log_timestamp__year=year
    )

    total_searches = searches.count()

    property_types = searches.values(
        'property_type__property_type_name'
    ).annotate(
        total=Count('search_log_id')
    ).order_by('-total')

    neighborhoods = searches.values(
        'neighborhood__neighborhood_name'
    ).annotate(
        total=Count('search_log_id')
    ).order_by('-total')

    price_ranges = searches.values(
        'price_range__price_range_name'
    ).annotate(
        total=Count('search_log_id')
    ).order_by('-total')

    # Create PDF response
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = (
        f'attachment; filename="Monthly_Search_Report_{year}_{month:02d}.pdf"'
    )

    doc = SimpleDocTemplate(
        response,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    styles['Heading3'].fontName = 'Helvetica-Bold'
    elements = []

    # Report heading
    elements.append(Paragraph('CK Real Estate', styles['Title']))
    elements.append(Spacer(1, 10))
    elements.append(
        Paragraph('Monthly Property Search Report', styles['Heading2'])
    )
    elements.append(
        Paragraph(
            f'Reporting Period: {calendar.month_name[month]} {year}',
            styles['Normal']
        )
    )
    elements.append(Spacer(1, 15))
    elements.append(
        Paragraph(f'Total Searches: {total_searches}', styles['Heading3'])
    )
    elements.append(Spacer(1, 15))

    # Helper to create a report table
    def add_table(title, records, field_name):
        elements.append(Paragraph(title, styles['Heading3']))

        data = [[title[:-1] if title.endswith('s') else title, 'Searches']]

        for record in records:
            data.append([
                record[field_name] or 'Not Specified',
                str(record['total'])
            ])

        if len(data) == 1:
            data.append(['No searches found', '0'])

        table = Table(data, colWidths=[400, 100], repeatRows=1)

        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#304739')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('ALIGN', (1, 0), (1, -1), 'CENTER'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('TOPPADDING', (0, 0), (-1, 0), 10),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))

        elements.append(table)
        elements.append(Spacer(1, 20))

    # Report tables
    add_table(
        'Property Types',
        property_types,
        'property_type__property_type_name'
    )

    add_table(
        'Neighborhoods',
        neighborhoods,
        'neighborhood__neighborhood_name'
    )

    add_table(
        'Price Ranges',
        price_ranges,
        'price_range__price_range_name'
    )

    # Generate PDF
    doc.build(elements)

    return response