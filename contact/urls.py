from django.urls import path
from . import views

urlpatterns = [
    path('', views.contact_list, name='contact_list'),
    path('submit/', views.contact_submit, name='contact_submit'),
]