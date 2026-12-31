import uuid
from decimal import Decimal, InvalidOperation
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Order
from admin_app.models import Service

MAX_ORDER_AMOUNT = Decimal('9999999999.99')


@login_required(login_url='customer_login')
def order_list(request):
    orders = Order.objects.filter(customer=request.user).order_by('-created_at')
    return render(request, 'orders/order_list.html', {'orders': orders})


@login_required(login_url='customer_login')
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk, customer=request.user)
    return render(request, 'orders/order_detail.html', {'order': order})


@login_required(login_url='customer_login')
def order_create(request):
    services = Service.objects.filter(is_active=True).order_by('price')

    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        quantity_raw = request.POST.get('quantity', '1').strip()
        service_id = request.POST.get('service_id', '').strip()
        amount_raw = request.POST.get('total_amount', '').strip()

        form_data = {
            'services': services,
            'title': title,
            'description': description,
            'quantity': quantity_raw or '1',
            'service_id': service_id,
            'total_amount': amount_raw or '0.00',
        }

        if not title:
            messages.error(request, 'Please enter an order title.')
            return render(request, 'orders/order_create.html', form_data)

        try:
            quantity = max(1, int(quantity_raw))
        except ValueError:
            messages.error(request, 'Please enter a valid quantity.')
            return render(request, 'orders/order_create.html', form_data)

        total_amount = Decimal('0.00')
        if service_id:
            service = Service.objects.filter(pk=service_id, is_active=True).first()
            if service:
                total_amount = service.price * quantity
        elif amount_raw:
            try:
                parsed = Decimal(amount_raw)
            except InvalidOperation:
                messages.error(request, 'Please enter a valid numeric amount.')
                return render(request, 'orders/order_create.html', form_data)

            if parsed < 0:
                messages.error(request, 'Amount cannot be negative.')
                return render(request, 'orders/order_create.html', form_data)

            # Max 10 digits before decimal point
            integer_part = amount_raw.split('.', 1)[0].lstrip('-')
            if len(integer_part) > 10 or parsed > MAX_ORDER_AMOUNT:
                messages.error(request, 'Amount cannot exceed 10 digits (max 9,999,999,999).')
                return render(request, 'orders/order_create.html', form_data)

            total_amount = parsed.quantize(Decimal('0.01'))

        if total_amount > MAX_ORDER_AMOUNT:
            messages.error(request, 'Total amount cannot exceed 10 digits (max 9,999,999,999).')
            return render(request, 'orders/order_create.html', form_data)

        order_number = f"ORD-{uuid.uuid4().hex[:6].upper()}"
        order = Order.objects.create(
            customer=request.user,
            order_number=order_number,
            title=title,
            description=description,
            quantity=quantity,
            total_amount=total_amount,
            status='pending',
        )
        messages.success(request, f'Order #{order.order_number} placed successfully!')
        return redirect('order_detail', pk=order.pk)

    return render(request, 'orders/order_create.html', {'services': services})
