from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from admin_app.decorators import custom_admin_required

from .models import Payment


@custom_admin_required
def payment_list(request):
    if request.method == 'POST':
        payment_id = request.POST.get('payment_id')
        new_status = request.POST.get('status')
        valid_statuses = dict(Payment.PAYMENT_STATUS).keys()
        if payment_id and new_status in valid_statuses:
            payment = get_object_or_404(Payment, pk=payment_id)
            payment.status = new_status
            payment.save(update_fields=['status'])
            messages.success(request, f'Payment {payment.transaction_id} marked as {new_status}.')
        return redirect('payment_list')

    payments = Payment.objects.all().order_by('-payment_date')
    return render(request, 'payment/payment_list.html', {
        'active_nav': 'payments',
        'payments': payments,
        'total_payments': payments.count(),
        'status_choices': Payment.PAYMENT_STATUS,
    })
