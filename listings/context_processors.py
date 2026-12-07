from .models import PriceRange, PropertyType, Neighborhood


def search_options(request):
    return {
        'search_price_ranges': PriceRange.objects.all().order_by(
            'price_range_minimum'
        ),
        'search_property_types': PropertyType.objects.all().order_by(
            'property_type_name'
        ),
        'search_neighborhoods': Neighborhood.objects.all().order_by(
            'neighborhood_name'
        ),
    }