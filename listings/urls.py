
from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

urlpatterns = [

    # Homepage - Featured Property
    path('', views.home, name='home'),

    # Login
    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='listings/login.html'
        ),
        name='login'
    ),

    # Logout
    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),

    # Houses for Sale - All Listings
    path('properties/', views.property_list, name='property_list'),

    # Manage Listings
    path('manage/', views.manage_listings, name='manage_listings'),

    # Add Listing
    path('add/', views.add_listing, name='add_listing'),

    # Update Listing
    path(
        'update/<int:property_id>/',
        views.update_listing,
        name='update_listing'
    ),

    # Property Photos
    path(
        'photos/<int:photo_id>/',
        views.property_photo,
        name='property_photo'
    ),
    # Property details
    path(
    '<int:property_id>/',
    views.property_detail,
    name='property_detail'
    ),
    # Remove listing
    path(
    'remove/<int:property_id>/',
    views.remove_listing,
    name='remove_listing'
),
    # Realtor profile
    path('realtor-profile/', views.realtor_profile, name='realtor_profile'),
    path(
    "realtor-photo/<int:profile_id>/",
    views.realtor_photo,
    name="realtor_photo"
    ),
    path(
        'realtor-profile/edit/',
        views.edit_realtor_profile,
        name='edit_realtor_profile'
    ),
   path('omaha-events/', views.omaha_events, name='omaha_events'),
   path('local-resource-image/<int:resource_id>/', views.local_resource_image, name='local_resource_image'),
   path('monthly-report/', views.monthly_report, name='monthly_report'),
   path('generate-report/', views.generate_report, name='generate_report'),
   path( 'download-report/', views.download_monthly_report, name='download_report'
),
]
