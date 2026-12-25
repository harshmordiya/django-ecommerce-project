from django.contrib import admin
from .models import Payment

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'customer_name',
        'order_reference',
        'amount',
        'payment_method',
        'status',
        'payment_date'
    )

    list_filter = (
        'status',
        'payment_method',
    )

    search_fields = (
        'customer_name',
        'transaction_id',
        'order_reference',
    )

    list_editable = ('status',)