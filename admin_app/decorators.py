from functools import wraps
from urllib.parse import urlencode

from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse


def custom_admin_required(view_func):
    """Require an authenticated staff/admin user; otherwise redirect to custom admin login."""
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            login_url = reverse('admin_login')
            query = urlencode({'next': request.get_full_path()})
            return redirect(f'{login_url}?{query}')

        if not request.user.is_staff:
            messages.error(request, 'Administrator access is required. Please sign in with an admin account.')
            return redirect('admin_login')

        return view_func(request, *args, **kwargs)

    return _wrapped
