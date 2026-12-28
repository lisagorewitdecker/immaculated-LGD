from django.conf import settings
from django.test import SimpleTestCase

from immaculater.settings import _socialaccount_providers


class SocialAccountProviderSettingsTest(SimpleTestCase):
  def test_providers_require_complete_credentials(self):
    providers = _socialaccount_providers({
      'ALLAUTH_GOOGLE_CLIENT_ID': 'google-client',
      'ALLAUTH_APPLE_CLIENT_ID': 'apple-service',
      'ALLAUTH_APPLE_KEY_ID': 'apple-key-id',
      'ALLAUTH_APPLE_TEAM_ID': 'apple-team-id',
    })

    self.assertEqual(providers, {})

  def test_google_and_apple_credentials_are_mapped(self):
    providers = _socialaccount_providers({
      'ALLAUTH_GOOGLE_CLIENT_ID': 'google-client',
      'ALLAUTH_GOOGLE_SECRET': 'google-secret',
      'ALLAUTH_APPLE_CLIENT_ID': 'apple.service.id',
      'ALLAUTH_APPLE_KEY_ID': 'apple-key-id',
      'ALLAUTH_APPLE_TEAM_ID': 'apple-team-id',
      'ALLAUTH_APPLE_PRIVATE_KEY': '-----BEGIN PRIVATE KEY-----\\nprivate-key\\n-----END PRIVATE KEY-----',
    })

    self.assertEqual(providers['google']['APP'], {
      'client_id': 'google-client',
      'secret': 'google-secret',
    })
    self.assertEqual(providers['google']['SCOPE'], ['profile', 'email'])
    self.assertTrue(providers['google']['EMAIL_AUTHENTICATION'])
    self.assertEqual(providers['apple']['APP']['client_id'], 'apple.service.id')
    self.assertEqual(providers['apple']['APP']['secret'], 'apple-key-id')
    self.assertEqual(providers['apple']['APP']['key'], 'apple-team-id')
    self.assertTrue(providers['apple']['EMAIL_AUTHENTICATION'])
    self.assertEqual(
        providers['apple']['APP']['settings']['certificate_key'],
        '-----BEGIN PRIVATE KEY-----\nprivate-key\n-----END PRIVATE KEY-----')

  def test_verified_social_email_auto_connect_is_enabled(self):
    self.assertTrue(settings.SOCIALACCOUNT_EMAIL_AUTHENTICATION_AUTO_CONNECT)