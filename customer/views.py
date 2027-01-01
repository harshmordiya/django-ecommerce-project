import re

from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.utils.http import url_has_allowed_host_and_scheme
from django.contrib import messages
from .models import CustomerProfile

def valid_full_name(name):
    name = name.strip()
    return (
        1 <= len(name) <= 20
        and re.fullmatch(r"[A-Za-z]+(?: [A-Za-z]+)*", name) is not None
    )

def valid_email(email):
    email = email.strip()
    email_pattern = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.com"

    if not re.fullmatch(email_pattern, email, re.IGNORECASE):
        return False

    try:
        validate_email(email)
        return True
    except ValidationError:
        return False

def valid_contact(contact):
    contact = contact.strip()
    return re.fullmatch(r"[0-9]{10}", contact) is not None

def valid_password(password):
    return 8 <= len(password) <= 12


def customer_login(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect("admin_dashboard")
        return redirect("home")

    if request.method == "GET":
        return render(request, "customer/login.html")

    identifier = request.POST.get("email", "").strip()
    password = request.POST.get("password", "")

    if not identifier or not password:
        messages.error(request, "Please enter your email or Admin ID and password.")
        return render(request, "customer/login.html", {"email": identifier})

    direct_user = authenticate(request, username=identifier, password=password)

    if direct_user is None and "@" in identifier:
        matched_staff = User.objects.filter(
            email__iexact=identifier.lower(),
            is_staff=True
        ).first()

        if matched_staff:
            direct_user = authenticate(
                request,
                username=matched_staff.username,
                password=password
            )

    if direct_user is not None and direct_user.is_staff:
        login(request, direct_user)
        messages.success(
            request,
            f"Welcome back, {direct_user.first_name or direct_user.username}!"
        )
        return redirect("admin_dashboard")

    if "@" in identifier:
        if not valid_email(identifier):
            messages.error(
                request,
                "Please enter a valid email address ending exactly with .com."
            )
            return render(request, "customer/login.html", {"email": identifier})

    if not valid_password(password):
        messages.error(
            request,
            "Password must be between 8 and 12 characters."
        )
        return render(request, "customer/login.html", {"email": identifier})

    user = direct_user

    if user is None and "@" in identifier:
        identifier_lower = identifier.lower()
        user = authenticate(
            request,
            username=identifier_lower,
            password=password
        )

        if user is None:
            matched_user = User.objects.filter(
                email__iexact=identifier_lower
            ).first()

            if matched_user:
                user = authenticate(
                    request,
                    username=matched_user.username,
                    password=password
                )

    if user is not None:
        login(request, user)
        messages.success(
            request,
            f"Welcome back, {user.first_name or user.username}!"
        )

        next_url = request.GET.get("next") or request.POST.get("next")

        if next_url and url_has_allowed_host_and_scheme(
            url=next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure()
        ):
            return redirect(next_url)

        return redirect("home")

    messages.error(request, "Invalid email/Admin ID or password.")
    return render(request, "customer/login.html", {"email": identifier})


def customer_register(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        full_name = request.POST.get("full_name", "").strip()
        email = request.POST.get("email", "").strip().lower()
        contact = request.POST.get("contact", "").strip()
        password = request.POST.get("password", "")
        confirm_password = request.POST.get("confirm_password", "")

        form_data = {
            "full_name": full_name,
            "email": email,
            "contact": contact,
        }

        if not all([full_name, email, contact, password, confirm_password]):
            messages.error(request, "Please fill in all required fields.")
            return render(request, "customer/register.html", form_data)

        if not valid_full_name(full_name):
            messages.error(
                request,
                "Full name must contain only English letters and spaces (maximum 20 characters)."
            )
            return render(request, "customer/register.html", form_data)

        if not valid_email(email):
            messages.error(
                request,
                "Please enter a valid email address ending exactly with .com."
            )
            return render(request, "customer/register.html", form_data)

        if User.objects.filter(email__iexact=email).exists() or User.objects.filter(username__iexact=email).exists():
            messages.error(request, "This email is already registered.")
            return render(request, "customer/register.html", form_data)

        if not valid_contact(contact):
            messages.error(
                request,
                "Contact number must contain exactly 10 numeric digits."
            )
            return render(request, "customer/register.html", form_data)

        if not valid_password(password):
            messages.error(
                request,
                "Password must be between 8 and 12 characters."
            )
            return render(request, "customer/register.html", form_data)

        if not valid_password(confirm_password):
            messages.error(
                request,
                "Confirm password must be between 8 and 12 characters."
            )
            return render(request, "customer/register.html", form_data)

        if password != confirm_password:
            messages.error(
                request,
                "Password and confirm password do not match."
            )
            return render(request, "customer/register.html", form_data)

        name_parts = full_name.split(" ", 1)

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=name_parts[0],
            last_name=name_parts[1] if len(name_parts) > 1 else ""
        )

        CustomerProfile.objects.create(
            user=user,
            contact=contact
        )

        messages.success(
            request,
            "Account created successfully! Please sign in."
        )
        return redirect("customer_login")

    return render(request, "customer/register.html")

@login_required(login_url="customer_login")
def customer_profile(request):
    profile, _ = CustomerProfile.objects.get_or_create(
        user=request.user,
        defaults={"contact": ""}
    )
    user_orders = request.user.orders.all() if hasattr(request.user, "orders") else None
    order_count = user_orders.count() if user_orders is not None else 0
    pending_orders = user_orders.filter(status="pending").count() if user_orders is not None else 0
    completed_orders = user_orders.filter(status="completed").count() if user_orders is not None else 0
    recent_orders = user_orders.order_by("-created_at")[:3] if user_orders is not None else []

    return render(
        request,
        "customer/profile.html",
        {
            "profile": profile,
            "order_count": order_count,
            "pending_orders": pending_orders,
            "completed_orders": completed_orders,
            "recent_orders": recent_orders,
        }
    )

@login_required(login_url="customer_login")
def customer_change_password(request):
    if request.method == "POST":
        current_password = request.POST.get("current_password", "")
        new_password = request.POST.get("new_password", "")
        confirm_password = request.POST.get("confirm_password", "")

        if not all([current_password, new_password, confirm_password]):
            messages.error(request, "Please fill in all password fields.")
            return render(request, "customer/change_password.html")

        if not request.user.check_password(current_password):
            messages.error(request, "Current password is incorrect.")
            return render(request, "customer/change_password.html")

        if not valid_password(new_password):
            messages.error(request, "New password must be between 8 and 12 characters.")
            return render(request, "customer/change_password.html")

        if new_password != confirm_password:
            messages.error(request, "New password and confirm password do not match.")
            return render(request, "customer/change_password.html")

        if new_password == current_password:
            messages.error(request, "New password must be different from your current password.")
            return render(request, "customer/change_password.html")

        request.user.set_password(new_password)
        request.user.save()
        update_session_auth_hash(request, request.user)
        messages.success(request, "Your password has been updated successfully.")
        return redirect("customer_change_password")

    return render(request, "customer/change_password.html")


def customer_forgot_password(request):
    if request.user.is_authenticated:
        return redirect("customer_change_password")

    if request.method == "POST":
        email = request.POST.get("email", "").strip().lower()
        contact = request.POST.get("contact", "").strip()
        new_password = request.POST.get("new_password", "")
        confirm_password = request.POST.get("confirm_password", "")

        form_data = {
            "email": email,
            "contact": contact,
        }

        if not all([email, contact, new_password, confirm_password]):
            messages.error(request, "Please fill in all required fields.")
            return render(request, "customer/forgot_password.html", form_data)

        if not valid_email(email):
            messages.error(request, "Please enter a valid email address ending exactly with .com.")
            return render(request, "customer/forgot_password.html", form_data)

        if not valid_contact(contact):
            messages.error(request, "Contact number must contain exactly 10 numeric digits.")
            return render(request, "customer/forgot_password.html", form_data)

        if not valid_password(new_password):
            messages.error(request, "New password must be between 8 and 12 characters.")
            return render(request, "customer/forgot_password.html", form_data)

        if new_password != confirm_password:
            messages.error(request, "New password and confirm password do not match.")
            return render(request, "customer/forgot_password.html", form_data)

        user = User.objects.filter(email__iexact=email, is_staff=False, is_superuser=False).first()
        profile = CustomerProfile.objects.filter(user=user, contact=contact).first() if user else None

        if not user or not profile:
            messages.error(request, "No customer account matches that email and contact number.")
            return render(request, "customer/forgot_password.html", form_data)

        user.set_password(new_password)
        user.save()
        messages.success(request, "Password reset successfully. Please sign in with your new password.")
        return redirect("customer_login")

    return render(request, "customer/forgot_password.html")


def customer_logout(request):
    logout(request)
    messages.success(request, "You have been logged out safely.")
    return redirect("home")