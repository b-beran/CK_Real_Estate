from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

urlpatterns = [
   #path('', views.home, name='home'),
    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='listings/login.html'
        ),
        name='login'
    ),

    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),

    #listing-related routes
    path('', views.property_list, name='property_list'),

    path('manage/', views.manage_listings, name='manage_listings'),

    path('add/', views.add_listing, name='add_listing'),

    path(
        'update/<int:property_id>/',
        views.update_listing,
        name='update_listing'
    ),

    path(
        'photos/<int:photo_id>/',
        views.property_photo,
        name='property_photo'
    ),
]