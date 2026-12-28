from unittest import mock

from allauth.socialaccount.models import SocialApp
from django.test import TestCase, override_settings
from django.urls import reverse

# collectstatic has not been run for the tests, so don't use the manifest storage.
_STORAGES = {
  'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
  'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
}


@override_settings(STORAGES=_STORAGES)
class LoginPageTest(TestCase):
  def _get_login_page(self):
    response = self.client.get('/todo/login', secure=True)
    self.assertEqual(response.status_code, 200)
    return response.content.decode('utf-8')

  @override_settings(USE_ALLAUTH=False)
  def test_legacy_slack_buttons(self):
    html = self._get_login_page()

    self.assertIn('id="btn-slacklogin" href="%s"' % reverse('slack_auth'), html)
    self.assertIn('id="btn-slacksignup"', html)
    self.assertIn('name="username"', html)
    self.assertIn('To sign up,', html)
    self.assertIn('New Account', html)

  @override_settings(USE_ALLAUTH=True)
  @mock.patch('todo.views.get_socialaccount_adapter')
  def test_allauth_without_social_apps_shows_email_signup(self, get_adapter):
    get_adapter.return_value.get_provider.side_effect = SocialApp.DoesNotExist

    html = self._get_login_page()

    self.assertNotIn('btn-slacklogin', html)
    self.assertNotIn('btn-slacksignup', html)
    self.assertNotIn('btn-googlelogin', html)
    self.assertNotIn('btn-applelogin', html)
    self.assertIn('name="login"', html)
    self.assertIn('action="/accounts/signup/?next=%2Ftodo%2F"', html)
    self.assertIn('name="email"', html)
    self.assertIn('name="password1"', html)
    self.assertIn('name="password2"', html)

  @override_settings(USE_ALLAUTH=True, EMAIL_ENABLED=True)
  @mock.patch('todo.views.get_socialaccount_adapter')
  def test_password_reset_link_when_email_is_enabled(self, get_adapter):
    get_adapter.return_value.get_provider.side_effect = SocialApp.DoesNotExist

    html = self._get_login_page()

    self.assertIn(
        'href="%s">Forgot password?</a>' % reverse('account_reset_password'), html)

  @override_settings(USE_ALLAUTH=True, EMAIL_ENABLED=False)
  @mock.patch('todo.views.get_socialaccount_adapter')
  def test_password_reset_link_uses_support_when_email_is_disabled(self, get_adapter):
    get_adapter.return_value.get_provider.side_effect = SocialApp.DoesNotExist

    html = self._get_login_page()

    self.assertIn('href="mailto:', html)
    self.assertIn('Forgot password?</a>', html)

  @override_settings(USE_ALLAUTH=True)
  @mock.patch('todo.views.get_socialaccount_adapter')
  def test_allauth_with_social_apps(self, get_adapter):
    providers = {provider_id: mock.Mock() for provider_id in ('google', 'apple', 'slack')}
    for provider_id, provider in providers.items():
      provider.get_login_url.return_value = (
          '/accounts/%s/login/?process=login&next=%%2Ftodo%%2F' % provider_id)

    def get_provider(request, provider_id):
      if provider_id not in providers:
        raise SocialApp.DoesNotExist
      return providers[provider_id]

    get_adapter.return_value.get_provider.side_effect = get_provider

    html = self._get_login_page()

    for provider_id, provider in providers.items():
      self.assertIn('id="btn-%slogin"' % provider_id, html)
      self.assertIn('id="btn-%ssignup"' % provider_id, html)
      self.assertIn(
          'action="/accounts/%s/login/?process=login&amp;next=%%2Ftodo%%2F"' % provider_id, html)
      provider.get_login_url.assert_called_once_with(
          mock.ANY, process='login', next='/todo/')
