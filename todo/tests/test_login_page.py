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

  @override_settings(USE_ALLAUTH=True)
  @mock.patch('todo.views.get_socialaccount_adapter')
  def test_allauth_without_slack_app_hides_slack_buttons(self, get_adapter):
    get_adapter.return_value.get_provider.side_effect = SocialApp.DoesNotExist

    html = self._get_login_page()

    self.assertNotIn('btn-slacklogin', html)
    self.assertNotIn('btn-slacksignup', html)
    self.assertIn('name="login"', html)

  @override_settings(USE_ALLAUTH=True)
  @mock.patch('todo.views.get_socialaccount_adapter')
  def test_allauth_with_slack_app(self, get_adapter):
    provider = get_adapter.return_value.get_provider.return_value
    provider.get_login_url.return_value = '/accounts/slack/login/?process=login&next=%2Ftodo%2F'

    html = self._get_login_page()

    self.assertIn(
      'id="btn-slacklogin" href="/accounts/slack/login/?process=login&amp;next=%2Ftodo%2F"', html)
    self.assertIn('id="btn-slacksignup"', html)
    provider.get_login_url.assert_called_once_with(mock.ANY, process='login', next='/todo/')
