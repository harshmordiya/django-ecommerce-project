from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from contact.models import ContactEnquiry
from orders.models import Order
from payment.models import Payment

from .decorators import custom_admin_required
from .models import Service


def admin_login(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('admin_dashboard')

    if request.method == 'POST':
        admin_id = request.POST.get('admin_id', '').strip()
        password = request.POST.get('password', '')
        next_url = request.POST.get('next', '') or request.GET.get('next', '')

        if not admin_id or not password:
            messages.error(request, 'Please enter both Admin ID and password.')
            return render(request, 'admin_app/login.html', {'admin_id': admin_id, 'next': next_url})

        user = authenticate(request, username=admin_id, password=password)
        if user is None and '@' in admin_id:
            matched_user = User.objects.filter(email__iexact=admin_id).first()
            if matched_user:
                user = authenticate(request, username=matched_user.username, password=password)

        if user is None:
            messages.error(request, 'Invalid Admin ID or password.')
            return render(request, 'admin_app/login.html', {'admin_id': admin_id, 'next': next_url})

        if not user.is_staff:
            messages.error(request, 'This account does not have administrator privileges.')
            return render(request, 'admin_app/login.html', {'admin_id': admin_id, 'next': next_url})

        login(request, user)
        messages.success(request, f'Welcome to the Admin Panel, {user.first_name or user.username}.')
        if next_url and url_has_allowed_host_and_scheme(
            url=next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            return redirect(next_url)
        return redirect('admin_dashboard')

    return render(request, 'admin_app/login.html', {'next': request.GET.get('next', '')})


def admin_logout(request):
    logout(request)
    messages.success(request, 'You have been logged out safely.')
    return redirect('home')


@custom_admin_required
def dashboard(request):
    total_customers = User.objects.filter(is_staff=False, is_superuser=False).count()
    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(status='pending').count()
    total_payments = Payment.objects.count()
    total_revenue = Payment.objects.filter(status='Completed').aggregate(total=Sum('amount'))['total'] or 0
    total_enquiries = ContactEnquiry.objects.count()
    new_enquiries = ContactEnquiry.objects.filter(status='New').count()
    total_services = Service.objects.count()

    recent_orders = Order.objects.select_related('customer').order_by('-created_at')[:5]
    recent_enquiries = ContactEnquiry.objects.order_by('-created_at')[:5]

    return render(request, 'admin_app/dashboard.html', {
        'active_nav': 'dashboard',
        'total_customers': total_customers,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'total_payments': total_payments,
        'total_revenue': total_revenue,
        'total_enquiries': total_enquiries,
        'new_enquiries': new_enquiries,
        'total_services': total_services,
        'recent_orders': recent_orders,
        'recent_enquiries': recent_enquiries,
    })


@custom_admin_required
def customer_list(request):
    customers = (
        User.objects.filter(is_staff=False, is_superuser=False)
        .select_related('customer_profile')
        .annotate(order_count=Count('orders'))
        .order_by('-date_joined')
    )
    return render(request, 'admin_app/customers.html', {
        'active_nav': 'customers',
        'customers': customers,
        'total_customers': customers.count(),
    })


@custom_admin_required
def order_manage(request):
    if request.method == 'POST':
        action = request.POST.get('action', 'update')
        order_id = request.POST.get('order_id')

        if action == 'delete' and order_id:
            order = get_object_or_404(Order, pk=order_id)
            order_number = order.order_number
            order.delete()
            messages.success(request, f'Order #{order_number} deleted successfully.')
            return redirect('admin_orders')

        new_status = request.POST.get('status')
        valid_statuses = dict(Order.ORDER_STATUS).keys()
        if order_id and new_status in valid_statuses:
            order = get_object_or_404(Order, pk=order_id)
            order.status = new_status
            order.save(update_fields=['status', 'updated_at'])
            messages.success(request, f'Order #{order.order_number} updated to {order.get_status_display()}.')
        return redirect('admin_orders')

    orders = Order.objects.select_related('customer').order_by('-created_at')
    return render(request, 'admin_app/orders.html', {
        'active_nav': 'orders',
        'orders': orders,
        'total_orders': orders.count(),
        'status_choices': Order.ORDER_STATUS,
    })


@custom_admin_required
def service_manage(request):
    if request.method == 'POST':
        action = request.POST.get('action', 'create')

        if action == 'create':
            name = request.POST.get('name', '').strip()
            description = request.POST.get('description', '').strip()
            price_raw = request.POST.get('price', '').strip()
            is_active = request.POST.get('is_active') == 'on'

            if not name or not description or not price_raw:
                messages.error(request, 'Please fill in service name, description, and price.')
            else:
                try:
                    price = Decimal(price_raw)
                    if price < 0:
                        raise InvalidOperation
                    Service.objects.create(
                        name=name,
                        description=description,
                        price=price,
                        is_active=is_active,
                    )
                    messages.success(request, f'Service "{name}" added successfully.')
                except InvalidOperation:
                    messages.error(request, 'Please enter a valid non-negative price.')

        elif action == 'toggle':
            service = get_object_or_404(Service, pk=request.POST.get('service_id'))
            service.is_active = not service.is_active
            service.save(update_fields=['is_active'])
            state = 'activated' if service.is_active else 'hidden'
            messages.success(request, f'Service "{service.name}" {state}.')

        elif action == 'delete':
            service = get_object_or_404(Service, pk=request.POST.get('service_id'))
            name = service.name
            service.delete()
            messages.success(request, f'Service "{name}" deleted.')

        return redirect('admin_services')

    services = Service.objects.all().order_by('-created_at')
    return render(request, 'admin_app/services.html', {
        'active_nav': 'services',
        'services': services,
        'total_services': services.count(),
    })
