from django.contrib.auth import views as auth_views
from listings.views import property_list
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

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
    path('listings/', views.property_list, name='property_list'),
]