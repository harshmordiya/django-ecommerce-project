import re
from pathlib import Path

from django.conf import settings
from django.test import TestCase
from django.urls import reverse

from admin_app.models import Service


class HomeAndSharedLayoutTests(TestCase):

    def test_home_page_has_all_sections_and_entry_points(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        html = response.content.decode('utf-8')

        for marker in [
            'class="site-header"',
            'class="site-footer"',
            'class="hero-wrapper"',
            'id="about-intro"',
            'id="services"',
            'id="benefits"',
            'id="process"',
            'id="pricing"',
            'id="faqs"',
            'class="cta-section"',
            'All Rights Reserved.',
        ]:
            self.assertIn(marker, html)

        self.assertIn('/static/images/hero-banner.jpg', html)
        self.assertTrue((Path(settings.BASE_DIR) / 'static' / 'images' / 'hero-banner.jpg').exists())
        self.assertTrue((Path(settings.BASE_DIR) / 'templates' / 'includes' / 'header.html').exists())
        self.assertTrue((Path(settings.BASE_DIR) / 'templates' / 'includes' / 'navbar.html').exists())
        self.assertTrue((Path(settings.BASE_DIR) / 'templates' / 'includes' / 'footer.html').exists())

        header = html.split('</header>')[0]
        self.assertIn(reverse('customer_login'), header)
        self.assertIn(reverse('customer_register'), header)
        self.assertIn('Login', header)
        self.assertIn('Register', header)

        footer = html.split('<footer')[1]
        self.assertIn(reverse('customer_login'), footer)
        self.assertIn(reverse('customer_register'), footer)
        self.assertIn('support@correctplatform.com', footer)
        self.assertIn('+91 98765 43210', footer)
        self.assertNotIn('Django Admin', footer)
        self.assertNotIn('Admin Dashboard', footer)

    def test_home_page_renders_live_db_services(self):
        Service.objects.create(
            name='Thesis Proofreading',
            description='Careful academic editing and formatting.',
            price='799.00',
            is_active=True,
        )
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Thesis Proofreading')
        self.assertContains(response, '799.00')

    def test_public_pages_share_header_and_footer(self):
        for name in ('home', 'about', 'contact_submit'):
            response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 200)
            html = response.content.decode('utf-8')
            self.assertIn('class="site-header"', html)
            self.assertIn('class="site-footer"', html)

    def test_auth_pages_omit_header_and_footer(self):
        for name in ('customer_login', 'customer_register'):
            response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 200)
            html = response.content.decode('utf-8')
            self.assertNotIn('class="site-header"', html)
            self.assertNotIn('class="site-footer"', html)

    def test_internal_links_and_anchors_work(self):
        home_html = self.client.get(reverse('home')).content.decode('utf-8')
        about_html = self.client.get(reverse('about')).content.decode('utf-8')
        contact_html = self.client.get(reverse('contact_submit')).content.decode('utf-8')

        combined_pages = {
            '/': home_html,
            '/about/': about_html,
            '/contact-enquiries/submit/': contact_html,
        }
        anchor_map = {
            path: set(re.findall(r'id="([^"]+)"', body))
            for path, body in combined_pages.items()
        }

        for body in combined_pages.values():
            for href in set(re.findall(r'href="(/[^"]*)"', body)):
                if href.startswith('/static/'):
                    rel = href.split('/static/', 1)[1].split('?', 1)[0]
                    self.assertTrue((Path(settings.BASE_DIR) / 'static' / rel).exists(), f'Missing static: {rel}')
                    continue
                path_only, _, frag = href.partition('#')
                path_only = path_only or '/'
                resp = self.client.get(path_only)
                self.assertIn(resp.status_code, (200, 302), f'Broken link: {href} -> {resp.status_code}')
                if frag and path_only in anchor_map:
                    self.assertIn(frag, anchor_map[path_only], f'Missing anchor: {href}')

    def test_static_css_integrity(self):
        css_path = Path(settings.BASE_DIR) / 'static' / 'css' / 'style.css'
        self.assertTrue(css_path.exists())
        css = css_path.read_text(encoding='utf-8')
        self.assertEqual(css.count('{'), css.count('}'))
        self.assertNotIn('/*', css)
        self.assertIn('@media (max-width: 960px)', css)
        self.assertIn('@media (max-width: 768px)', css)
        self.assertIn('@media (max-width: 600px)', css)
