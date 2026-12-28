import re
import unittest

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec
from django.conf import settings
from django.test import TestCase, override_settings


_STORAGES = {
  'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
  'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
}


@unittest.skipUnless(settings.USE_ALLAUTH, 'OAuth providers are installed only with USE_ALLAUTH=True')
@override_settings(STORAGES=_STORAGES)
class SocialProviderRedirectTest(TestCase):
  def test_google_and_apple_buttons_start_provider_flows(self):
    apple_private_key = ec.generate_private_key(ec.SECP256R1()).private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption()).decode('ascii')
    provider_settings = {
      'google': {
        'APP': {'client_id': 'google-test-client', 'secret': 'google-test-secret'},
        'SCOPE': ['profile', 'email'],
      },
      'apple': {
        'APP': {
          'client_id': 'apple.service.id',
          'secret': 'apple-test-key-id',
          'key': 'apple-test-team-id',
          'settings': {'certificate_key': apple_private_key},
        },
      },
    }

    with override_settings(SOCIALACCOUNT_PROVIDERS=provider_settings):
      response = self.client.get('/todo/login', secure=True)
      self.assertEqual(response.status_code, 200)
      html = response.content.decode('utf-8')

      provider_cases = [
        ('google', 'accounts.google.com', 'google-test-client'),
        ('apple', 'appleid.apple.com', 'apple.service.id'),
      ]
      for provider_id, expected_host, client_id in provider_cases:
        forms = re.findall(
            r'<form action="([^"]*)" method="post" class="d-inline">(.*?)</form>',
            html,
            re.DOTALL)
        action = next(
            action for action, content in forms if 'id="btn-%slogin"' % provider_id in content)
        action = action.replace('&amp;', '&')
        redirect = self.client.post(action, secure=True)

        self.assertEqual(redirect.status_code, 302)
        self.assertIn(expected_host, redirect['Location'])
        self.assertIn('client_id=%s' % client_id, redirect['Location'])