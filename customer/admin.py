from django.contrib import admin
from .models import CustomerProfile


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'get_email', 'contact')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'user__email', 'contact')

    @admin.display(description='Email')
    def get_email(self, obj):
        return obj.user.email
