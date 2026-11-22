from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from ...models import (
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


class Command(BaseCommand):
    help = "Load initial CK Real Estate data, or reset all CK Real Estate tables"

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Delete all CK Real Estate records before loading lookup data",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        if options["reset"]:
            self.stdout.write("Clearing CK Real Estate application data...")

            # Delete dependent records before their parent records.
            PropertyPhoto.objects.all().delete()
            PropertyFeature.objects.all().delete()
            SearchLog.objects.all().delete()
            LocalResource.objects.all().delete()

            Property.objects.all().delete()
            Profile.objects.all().delete()

            Feature.objects.all().delete()
            PriceRange.objects.all().delete()
            ResourceCategory.objects.all().delete()
            PropertyType.objects.all().delete()
            Neighborhood.objects.all().delete()
            PropertyStatus.objects.all().delete()

            self.stdout.write("All 12 CK Real Estate tables cleared.")

        property_types = [
            "Ranch",
            "Tudor",
            "Split-Entry",
            "Townhome",
            "Condominium",
        ]
        neighborhoods = [
            "Downtown",
            "Benson",
            "Happy Hollow",
            "Rockbrook",
        ]
        statuses = ["Available", "Pending", "Sold"]

        # Suggested optional attributes, agreed for this project.
        features = [
            "Finished Basement",
            "Fireplace",
            "Deck",
            "Fenced Yard",
            "Swimming Pool",
            "Solar Panels",
        ]
        resource_categories = [
            "Events",
            "Places to Visit",
            "Family Activities",
            "Restaurants",
        ]

        for name in property_types:
            PropertyType.objects.get_or_create(property_type_name=name)

        for name in neighborhoods:
            Neighborhood.objects.get_or_create(neighborhood_name=name)

        for name in statuses:
            PropertyStatus.objects.get_or_create(property_status_name=name)

        for name in features:
            Feature.objects.get_or_create(feature_name=name)

        for name in resource_categories:
            ResourceCategory.objects.get_or_create(resource_category_name=name)

        # Twenty non-overlapping $50,000 price ranges below $1,000,000.
        for minimum in range(0, 1_000_000, 50_000):
            maximum = minimum + 50_000
            range_name = f"${minimum:,} - ${maximum - 1:,}"
            PriceRange.objects.get_or_create(
                price_range_name=range_name,
                defaults={
                    "price_range_minimum": Decimal(minimum),
                    "price_range_maximum": Decimal(maximum) - Decimal("0.01"),
                },
            )

        self.stdout.write(
            self.style.SUCCESS("CK Real Estate initial data loaded successfully.")
        )
