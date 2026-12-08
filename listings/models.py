
from django.db import models


# 1. PROFILE
class Profile(models.Model):
    profile_id = models.AutoField(primary_key=True)
    profile_first_name = models.CharField(max_length=150)
    profile_last_name = models.CharField(max_length=150)
    profile_biography = models.TextField()
    profile_portrait_image = models.BinaryField(
        blank=True,
        null=True
    )
    profile_office_address = models.CharField(max_length=255)
    profile_phone = models.CharField(max_length=150)
    profile_email = models.EmailField(max_length=254)
    profile_website_url = models.URLField(max_length=2048)

    def __str__(self):
        return f"{self.profile_first_name} {self.profile_last_name}"


# 2. PROPERTY TYPE
class PropertyType(models.Model):
    property_type_id = models.AutoField(primary_key=True)
    property_type_name = models.CharField(max_length=150)

    def __str__(self):
        return self.property_type_name


# 3. NEIGHBORHOOD
class Neighborhood(models.Model):
    neighborhood_id = models.AutoField(primary_key=True)
    neighborhood_name = models.CharField(max_length=150)

    def __str__(self):
        return self.neighborhood_name


# 4. PROPERTY STATUS
class PropertyStatus(models.Model):
    property_status_id = models.AutoField(primary_key=True)
    property_status_name = models.CharField(max_length=150)

    def __str__(self):
        return self.property_status_name


# 5. PROPERTY
class Property(models.Model):
    property_id = models.AutoField(primary_key=True)

    property_type = models.ForeignKey(
        PropertyType,
        on_delete=models.PROTECT
    )

    neighborhood = models.ForeignKey(
        Neighborhood,
        on_delete=models.PROTECT
    )

    property_status = models.ForeignKey(
        PropertyStatus,
        on_delete=models.PROTECT
    )

    property_address = models.CharField(max_length=255)

    property_price = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    property_description = models.TextField()

    property_bedrooms = models.IntegerField()

    property_bathrooms = models.DecimalField(
        max_digits=3,
        decimal_places=1
    )

    property_garage_spaces = models.IntegerField()

    property_listed_date = models.DateField()

    property_removed_date = models.DateField(
        blank=True,
        null=True
    )

    property_is_featured = models.BooleanField(default=False)

    def __str__(self):
        return self.property_address


# 6. PROPERTY PHOTO
class PropertyPhoto(models.Model):
    property_photo_id = models.AutoField(primary_key=True)

    property = models.ForeignKey(
        Property,
        on_delete=models.CASCADE,
        related_name='photos'
    )

    property_photo_image = models.BinaryField()

    property_photo_order = models.IntegerField()

    def __str__(self):
        return f"Photo {self.property_photo_id}"


# 7. FEATURE
class Feature(models.Model):
    feature_id = models.AutoField(primary_key=True)
    feature_name = models.CharField(max_length=150)

    def __str__(self):
        return self.feature_name


# 8. PROPERTY FEATURE
class PropertyFeature(models.Model):
    property = models.ForeignKey(
        Property,
        on_delete=models.CASCADE
    )

    feature = models.ForeignKey(
        Feature,
        on_delete=models.PROTECT
    )

    property_feature_value = models.CharField(max_length=255)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['property', 'feature'],
                name='unique_property_feature'
            )
        ]

    def __str__(self):
        return f"{self.property} - {self.feature}"


# 9. PRICE RANGE
class PriceRange(models.Model):
    price_range_id = models.AutoField(primary_key=True)

    price_range_name = models.CharField(max_length=50)

    price_range_minimum = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    price_range_maximum = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    def __str__(self):
        return self.price_range_name


# 10. SEARCH LOG
class SearchLog(models.Model):
    search_log_id = models.AutoField(primary_key=True)

    property_type = models.ForeignKey(
        PropertyType,
        on_delete=models.SET_NULL,
        blank=True,
        null=True
    )

    neighborhood = models.ForeignKey(
        Neighborhood,
        on_delete=models.SET_NULL,
        blank=True,
        null=True
    )

    price_range = models.ForeignKey(
        PriceRange,
        on_delete=models.SET_NULL,
        blank=True,
        null=True
    )

    search_log_timestamp = models.DateTimeField()

    def __str__(self):
        return f"Search {self.search_log_id}"


# 11. RESOURCE CATEGORY
class ResourceCategory(models.Model):
    resource_category_id = models.AutoField(primary_key=True)

    resource_category_name = models.CharField(max_length=150)

    def __str__(self):
        return self.resource_category_name


# 12. LOCAL RESOURCE
class LocalResource(models.Model):
    local_resource_id = models.AutoField(primary_key=True)

    resource_category = models.ForeignKey(
        ResourceCategory,
        on_delete=models.PROTECT
    )

    local_resource_name = models.CharField(max_length=150)

    local_resource_url = models.URLField(max_length=2048)

    local_resource_description = models.TextField()

    local_resource_image = models.BinaryField(blank=True,null=True)

    local_resource_schedule = models.CharField(max_length=150,blank=True,default='')

    local_resource_location = models.CharField(max_length=255,blank=True,default='')

    def __str__(self):
        return self.local_resource_name

