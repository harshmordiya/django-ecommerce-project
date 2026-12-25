from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.admin_login, name='admin_login'),
    path('logout/', views.admin_logout, name='admin_logout'),
    path('', views.dashboard, name='admin_dashboard'),
    path('customers/', views.customer_list, name='admin_customers'),
    path('orders/', views.order_manage, name='admin_orders'),
    path('services/', views.service_manage, name='admin_services'),
]
