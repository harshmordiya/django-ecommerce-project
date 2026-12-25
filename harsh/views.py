from django.shortcuts import render
from admin_app.models import Service


def home(request):
    services = Service.objects.filter(is_active=True).order_by('price')[:3]
    return render(request, 'home.html', {'services': services})


def about(request):
    services = Service.objects.filter(is_active=True).order_by('price')
    return render(request, 'about.html', {'services': services})