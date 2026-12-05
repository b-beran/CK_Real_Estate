from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from ...models import (Profile, PropertyType, Neighborhood, PropertyStatus, Property,
                       PropertyPhoto, Feature, PropertyFeature, PriceRange, SearchLog,
                       ResourceCategory, LocalResource)

IMAGES = Path(__file__).resolve().parents[2] / 'sample_data' / 'images'
LOCAL_RESOURCE_IMAGES = IMAGES / 'local_resource'
EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp'}

# Title, URL, schedule, location, description, image filename.
SAMPLE_EVENTS = [
    (
        'Zoolightful',
        'https://zoolightful.omahazoo.com/',
        'Nov 21 – Jan 4',
        'Henry Doorly Zoo',
        'Make your holidays glow at Zoolightful with lights, lanterns, '
        'and interactive experiences.',
        'zoolightful.jpg',
    ),
    (
        'Wine Wednesday',
        'https://gather-omaha.com/wine-wednesday/',
        'Every Wednesday',
        'Gather in Omaha',
        'A recurring Wednesday gathering with select wine specials.',
        'wine_wednesday.jpg',
    ),
    (
        'Trans-Siberian Orchestra',
        'https://www.trans-siberian.com/pages/tour',
        'Nov 19',
        'Mid-America Center',
        'A holiday concert featuring music, lights, and a live performance.',
        'trans_siberian_orchestra.jpg',
    ),
    (
        'Omaha Mavericks vs Western Michigan (Hockey)',
        'https://events.unomaha.edu/event/omaha-hockey-vs-western-michigan',
        'Nov 20',
        'Baxter Arena',
        'Omaha Mavericks hockey game against Western Michigan.',
        'omaha_hockey.jpg',
    ),
    (
        'Village Pointe Tree Lighting',
        'https://www.reddevelopment.com/village-pointe/event/village-pointe-tree-lighting-holiday-celebration-presented-by-woodhouse-2/',
        'Nov 20',
        'Village Pointe Shopping Centre',
        'An annual tree lighting and holiday celebration.',
        'village_pointe.jpg',
    ),
]

# Fictional sample listings; no actual properties are advertised.

LISTINGS = [
    (
        '1234 Maple Street, Omaha, NE',
        'Ranch',
        'Benson',
        'Available',
        '285000',
        3,
        '2.0',
        2,
        ['Finished Basement', 'Fenced Yard'],
        'Charming 3-bedroom ranch home with a spacious living room, updated kitchen, and finished basement. A fenced backyard offers space for outdoor activities, with parks and neighborhood amenities nearby.',
        [
            'house1_front.jpg',
            'house1_livingRoom.jpg',
            'house1_kitchen.jpg',
            'house1_bedRoom.jpg',
        ],
    ),
    (
        '5678 Elmwood Drive, Omaha, NE',
        'Tudor',
        'Happy Hollow',
        'Available',
        '425000',
        4,
        '2.5',
        2,
        ['Fireplace', 'Deck'],
        'Beautiful 4-bedroom Tudor-style home with classic architectural details, a welcoming living room with a fireplace, and a spacious kitchen. A backyard deck provides a comfortable space for outdoor gatherings.',
        [
            'house2_front.jpg',
            'house2_livingRoom.jpg',
            'house2_kitchen.jpg',
            'house2_bedRoom.jpg',
        ],
    ),
    (
        '2345 Farnam Street, Omaha, NE',
        'Townhome',
        'Downtown',
        'Pending',
        '325000',
        2,
        '2.5',
        1,
        ['Deck'],
        'Modern 2-bedroom townhome with an open floor plan, bright living area, and contemporary kitchen. A private deck provides outdoor space, and the downtown setting offers convenient access to restaurants and entertainment.',
        [
            'house3_front.jpg',
            'house3_livingRoom.jpg',
            'house3_kitchen.jpg',
            'house3_bedRoom.jpg',
        ],
    ),
    (
        '7812 Oakwood Avenue, Omaha, NE',
        'Split-Entry',
        'Rockbrook',
        'Available',
        '375000',
        3,
        '2.0',
        2,
        ['Finished Basement', 'Fenced Yard'],
        'Well-maintained 3-bedroom split-entry home with a spacious living room, practical kitchen, and finished lower level suitable for a family room or home office. Includes a two-car garage and fenced backyard.',
        [
            'house4_front.jpg',
            'house4_livingRoom.jpg',
            'house4_kitchen.jpg',
            'house4_bedRoom.jpg',
        ],
    ),
    (
        '3456 Douglas Street, Omaha, NE',
        'Condominium',
        'Downtown',
        'Sold',
        '225000',
        2,
        '1.5',
        1,
        ['Solar Panels'],
        'Comfortable 2-bedroom condominium with an open living and dining area, modern kitchen, and natural light. Includes a dedicated garage space and solar panels, with shopping and dining nearby.',
        [
            'house5_front.jpg',
            'house5_livingRoom.jpg',
            'house5_kitchen.jpg',
            'house5_bedRoom.jpg',
        ],
    ),
]


def image_files(directory):
    if not directory.is_dir():
        return []
    return sorted((p for p in directory.iterdir() if p.is_file() and p.suffix.lower() in EXTENSIONS),
                  key=lambda p: p.name.lower())


class Command(BaseCommand):
    help = 'Load CK Real Estate lookup and demonstration data'

    def add_arguments(self, parser):
        parser.add_argument('--reset', action='store_true',
                            help='DANGER: delete all CK Real Estate records and exit without seeding')

    @transaction.atomic
    def handle(self, *args, **options):
        if options['reset']:
            self.stdout.write(self.style.WARNING('RESET requested: deleting ALL application data, including manually entered records.'))
            for model in (PropertyPhoto, PropertyFeature, SearchLog, LocalResource,
                          Property, Profile, Feature, PriceRange, ResourceCategory,
                          PropertyType, Neighborhood, PropertyStatus):
                model.objects.all().delete()
            self.stdout.write(self.style.SUCCESS('Reset complete. No sample data added.'))
            return

        for name in ('Ranch', 'Tudor', 'Split-Entry', 'Townhome', 'Condominium'):
            PropertyType.objects.get_or_create(property_type_name=name)
        for name in ('Downtown', 'Benson', 'Happy Hollow', 'Rockbrook'):
            Neighborhood.objects.get_or_create(neighborhood_name=name)
        for name in ('Available', 'Pending', 'Sold'):
            PropertyStatus.objects.get_or_create(property_status_name=name)
        for name in ('Finished Basement', 'Fireplace', 'Deck', 'Fenced Yard', 'Swimming Pool', 'Solar Panels'):
            Feature.objects.get_or_create(feature_name=name)
        for name in ('Events', 'Places to Visit', 'Family Activities', 'Restaurants'):
            ResourceCategory.objects.get_or_create(resource_category_name=name)
        for minimum in range(0, 1_000_000, 50_000):
            maximum = minimum + 50_000
            PriceRange.objects.get_or_create(
                price_range_name=f'${minimum:,} - ${maximum - 1:,}',
                defaults={'price_range_minimum': Decimal(minimum),
                          'price_range_maximum': Decimal(maximum) - Decimal('0.01')})

        # Add sample events with schedule, location, and image stored in the database.
        events_category = ResourceCategory.objects.get(resource_category_name='Events')
        for title, url, schedule, location, description, image_filename in SAMPLE_EVENTS:
            image_path = LOCAL_RESOURCE_IMAGES / image_filename
            image_bytes = image_path.read_bytes() if image_path.is_file() else None
            if image_bytes is None:
                self.stdout.write(self.style.WARNING(f'Missing event image: {image_path}'))

            LocalResource.objects.update_or_create(
                resource_category=events_category,
                local_resource_name=title,
                defaults={
                    'local_resource_url': url,
                    'local_resource_description': description,
                    'local_resource_schedule': schedule,
                    'local_resource_location': location,
                    'local_resource_image': image_bytes,
                },
            )

        portrait_path = IMAGES / 'realtor' / 'Realtor_image.PNG'
        portrait = portrait_path.read_bytes() if portrait_path.is_file() else None
        profile, created = Profile.objects.get_or_create(
            profile_first_name='Carlos', profile_last_name='Kosala',
            defaults={
                'profile_biography': "Carlos Kosala is the owner and broker of CK Real Estate. After earning his degree in Business Administration, he obtained his real estate license and began working with a well-respected brokerage in the Omaha area. After gaining experience and building a successful career, Carlos earned his broker's license and started his own real estate business. He now operates CK Real Estate, helping clients with their real estate needs in the Omaha area.",
                'profile_portrait_image': portrait,
                'profile_office_address': 'Sample office address, Omaha, NE',
                'profile_phone': '402-555-0100',
                'profile_email': 'carlos@ckrealestate.example',
                'profile_website_url': 'https://example.com',
            })
        if not created and portrait and not profile.profile_portrait_image:
            profile.profile_portrait_image = portrait
            profile.save(update_fields=['profile_portrait_image'])
        if portrait is None:
            self.stdout.write(self.style.WARNING(f'No realtor portrait found at: {portrait_path}'))

        # Each listing explicitly names its own four photographs.
        for index, (address, kind, area, status, price, beds, baths, garage,
                    features, description, image_names) in enumerate(LISTINGS):
            obj, created = Property.objects.get_or_create(
                property_address=address,
                defaults={
                    'property_type': PropertyType.objects.get(property_type_name=kind),
                    'neighborhood': Neighborhood.objects.get(neighborhood_name=area),
                    'property_status': PropertyStatus.objects.get(property_status_name=status),
                    'property_price': Decimal(price),
                    'property_description': description,
                    'property_bedrooms': beds,
                    'property_bathrooms': Decimal(baths),
                    'property_garage_spaces': garage,
                    'property_listed_date': datetime(2026, 10, 1).date() + timedelta(days=index * 5),
                    'property_is_featured': False,
                })
            if created and index == 0 and not Property.objects.filter(property_is_featured=True).exists():
                obj.property_is_featured = True
                obj.save(update_fields=['property_is_featured'])
            for name in features:
                PropertyFeature.objects.get_or_create(
                    property=obj, feature=Feature.objects.get(feature_name=name),
                    defaults={'property_feature_value': 'Yes'})
            for order, filename in enumerate(image_names, start=1):
                path = IMAGES / 'properties' / filename
                if not path.is_file():
                    self.stdout.write(self.style.WARNING(
                        f'Missing image for {address}: {path}'
                    ))
                    continue
                if path.suffix.lower() not in EXTENSIONS:
                    self.stdout.write(self.style.WARNING(
                        f'Unsupported image format: {path}'
                    ))
                    continue
                if not PropertyPhoto.objects.filter(
                    property=obj, property_photo_order=order
                ).exists():
                    PropertyPhoto.objects.create(
                        property=obj,
                        property_photo_order=order,
                        property_photo_image=path.read_bytes(),
                    )

        types = list(PropertyType.objects.order_by('property_type_id'))
        areas = list(Neighborhood.objects.order_by('neighborhood_id'))
        ranges = list(PriceRange.objects.filter(price_range_minimum__gte=200000,
                                                 price_range_minimum__lt=500000).order_by('price_range_minimum'))
        # 15 deterministic searches per month, September–November 2026.
        for month in (9, 10, 11):
            for i in range(15):
                stamp = timezone.make_aware(datetime(2026, month, i + 1, 10 + i % 8, i),
                                            timezone.get_current_timezone())
                SearchLog.objects.get_or_create(
                    search_log_timestamp=stamp,
                    defaults={'property_type': types[i % len(types)],
                              'neighborhood': areas[i % len(areas)],
                              'price_range': ranges[i % len(ranges)]})

        # One search in 2025 to verify the report filters by both month and year.
        stamp_2025 = timezone.make_aware(
            datetime(2025, 10, 15, 14, 30),
            timezone.get_current_timezone(),
        )
        SearchLog.objects.get_or_create(
            search_log_timestamp=stamp_2025,
            defaults={
                'property_type': types[0],
                'neighborhood': areas[0],
                'price_range': ranges[0],
            },
        )

        self.stdout.write(self.style.SUCCESS('CK Real Estate sample data loaded successfully.'))
