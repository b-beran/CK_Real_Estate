from django.shortcuts import render
from .models import Property


def home(request):


    return render(request, 'listings/home.html', {

    })