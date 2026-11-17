"""
URL configuration for ck_real_estate project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from listings.views import home, property_list, add_listing, manage_properties, property_photo, update_listing
from django.urls import path, include
from django.contrib import admin

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
    path('', include('listings.urls')),
    path('add-listing/', add_listing, name='add_listing'),
    path('manage-properties/', manage_properties, name='manage_properties'),
    path('property-photos/<int:photo_id>/', property_photo, name='property_photo'),
    path('update-listing/<int:property_id>/', update_listing, name='update_listing'),

]
