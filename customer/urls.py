from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.customer_login, name='customer_login'),
    path('register/',views.customer_register,name='customer_register'),
    path('profile/',views.customer_profile,name='customer_profile'),
    path("logout/", views.customer_logout, name="customer_logout"),
]
