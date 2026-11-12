
from django.contrib import admin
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
admin.site.register(Profile)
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
admin.site.register(LocalResource)

