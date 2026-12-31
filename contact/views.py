from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from admin_app.decorators import custom_admin_required
from customer.views import valid_contact, valid_email, valid_full_name

from .models import ContactEnquiry


@custom_admin_required
def contact_list(request):
    if request.method == 'POST':
        enquiry_id = request.POST.get('enquiry_id')
        new_status = request.POST.get('status')
        valid_statuses = dict(ContactEnquiry.ENQUIRY_STATUS).keys()
        if enquiry_id and new_status in valid_statuses:
            enquiry = get_object_or_404(ContactEnquiry, pk=enquiry_id)
            enquiry.status = new_status
            enquiry.save(update_fields=['status'])
            messages.success(request, f'Enquiry #{enquiry.id} updated to {new_status}.')
        return redirect('contact_list')

    enquiries = ContactEnquiry.objects.all().order_by('-created_at')
    return render(request, 'contact/contact_list.html', {
        'active_nav': 'enquiries',
        'enquiries': enquiries,
        'total_enquiries': enquiries.count(),
        'status_choices': ContactEnquiry.ENQUIRY_STATUS,
    })


def contact_submit(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip().lower()
        phone = request.POST.get('phone', '').strip()
        subject = request.POST.get('subject', '').strip()
        message_body = request.POST.get('message', '').strip()

        form_data = {
            'name': name,
            'email': email,
            'phone': phone,
            'subject': subject,
            'message': message_body,
        }

        if not all([name, email, phone, subject, message_body]):
            messages.error(request, 'Please fill in all fields before submitting.')
            return render(request, 'contact/contact_form.html', form_data)

        if not valid_full_name(name):
            messages.error(
                request,
                'Full name must contain only English letters and spaces (maximum 20 characters).'
            )
            return render(request, 'contact/contact_form.html', form_data)

        if not valid_contact(phone):
            messages.error(
                request,
                'Phone number must contain exactly 10 numeric digits.'
            )
            return render(request, 'contact/contact_form.html', form_data)

        if not valid_email(email):
            messages.error(
                request,
                'Please enter a valid email address ending exactly with .com.'
            )
            return render(request, 'contact/contact_form.html', form_data)

        ContactEnquiry.objects.create(
            name=name,
            email=email,
            phone=phone,
            subject=subject,
            message=message_body,
        )
        messages.success(request, 'Thank you! Your enquiry has been submitted successfully.')
        return redirect('contact_submit')

    return render(request, 'contact/contact_form.html')
