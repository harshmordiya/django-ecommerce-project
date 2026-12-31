from django.shortcuts import render
from admin_app.models import Service


def home(request):
    services = Service.objects.filter(is_active=True).order_by('price')[:3]

    default_services = [
        {
            'tag': 'Service 01',
            'name': 'Assignment Formatting & Review',
            'description': (
                'Clean structure, grammar polishing, proper citations, and '
                'submission-ready formatting for class assignments.'
            ),
            'price': '299.00',
            'featured': False,
        },
        {
            'tag': 'Most Popular',
            'name': 'Project Report & Documentation',
            'description': (
                'Well-organized academic reports covering chapter layout, '
                'tables, visual summaries, and complete reference formatting.'
            ),
            'price': '499.00',
            'featured': True,
        },
        {
            'tag': 'Service 03',
            'name': 'Presentations & Case Studies',
            'description': (
                'Concise slide decks, structured analysis notes, and clear '
                'case study summaries built for classroom presentations.'
            ),
            'price': '399.00',
            'featured': False,
        },
    ]

    benefits = [
        {
            'number': '01',
            'title': 'On-Time Delivery',
            'description': 'Every request follows a clear timeline so you receive finished work ahead of deadlines.',
        },
        {
            'number': '02',
            'title': 'Transparent Pricing',
            'description': 'See straightforward service rates upfront before you place an order, with no hidden fees.',
        },
        {
            'number': '03',
            'title': 'Dedicated Order Tracking',
            'description': 'Follow progress from pending to completed inside your personal student account.',
        },
        {
            'number': '04',
            'title': 'Responsive Support',
            'description': 'Reach out anytime through our enquiry form for guidance on timelines or custom tasks.',
        },
    ]

    process_steps = [
        {
            'step': '1',
            'title': 'Create Account',
            'description': 'Sign up with your name, email, and contact number in under a minute.',
        },
        {
            'step': '2',
            'title': 'Submit Order',
            'description': 'Select a service package or enter your assignment requirements and notes.',
        },
        {
            'step': '3',
            'title': 'Track Progress',
            'description': 'Check live updates as your order moves from pending to processing.',
        },
        {
            'step': '4',
            'title': 'Receive & Review',
            'description': 'Access completed order details and stay connected for any follow-up support.',
        },
    ]

    faqs = [
        {
            'question': 'How do I submit an assignment order?',
            'answer': (
                'Create or sign in to your CORRECT account, open Place Order, enter your '
                'title and instructions, pick an optional service package, and submit.'
            ),
        },
        {
            'question': 'How is pricing calculated for my request?',
            'answer': (
                'Selecting a listed service package calculates the estimated total automatically '
                'by quantity. For custom requirements, enter an estimate or contact us for a quote.'
            ),
        },
        {
            'question': 'Can I track the status of my order?',
            'answer': (
                'Yes. Open My Orders from the top navigation or your profile page to see '
                'live status updates from Pending to Processing and Completed.'
            ),
        },
        {
            'question': 'Do I need an account to send a contact enquiry?',
            'answer': (
                'No. You can visit the Contact Us page anytime without logging in and send '
                'questions about services, pricing, or deadlines.'
            ),
        },
    ]

    context = {
        'services': services,
        'default_services': default_services,
        'benefits': benefits,
        'process_steps': process_steps,
        'faqs': faqs,
        'total_active_services': Service.objects.filter(is_active=True).count(),
    }
    return render(request, 'home.html', context)


def about(request):
    services = Service.objects.filter(is_active=True).order_by('price')
    return render(request, 'about.html', {'services': services})
