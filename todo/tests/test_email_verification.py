import re

from allauth.account.models import EmailAddress
from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils.http import int_to_base36


_AUTHENTICATION_BACKENDS = (
    'django.contrib.auth.backends.ModelBackend',
    'allauth.account.auth_backends.AuthenticationBackend',
)


@override_settings(
    USE_ALLAUTH=True,
    ROOT_URLCONF='todo.tests.allauth_urls',
    AUTHENTICATION_BACKENDS=_AUTHENTICATION_BACKENDS,
    ACCOUNT_EMAIL_VERIFICATION='mandatory',
    ACCOUNT_LOGIN_ON_EMAIL_CONFIRMATION=True,
    EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
    EMAIL_ENABLED=True,
    DEFAULT_FROM_EMAIL='lgorewit@icloud.com',
)
class EmailVerificationFlowTest(TestCase):
  def _sign_up(self, email='new-user@example.com'):
    return self.client.post('/accounts/signup/', {
      'email': email,
      'password1': 'sufficiently-strong-password-12',
      'password2': 'sufficiently-strong-password-12',
      'next': '/todo/',
    }, secure=True)

  def _confirmation_url(self, message):
    match = re.search(r'/accounts/confirm-email/([^/?\s"<>]+)/', message.body)
    self.assertIsNotNone(match, message.body)
    return reverse('account_confirm_email', kwargs={'key': match.group(1)})

  def test_signup_requires_email_confirmation_before_login(self):
    response = self._sign_up()

    self.assertIn(response.status_code, (200, 302))
    user = get_user_model().objects.get(email='new-user@example.com')
    address = EmailAddress.objects.get(user=user, email='new-user@example.com')
    self.assertFalse(address.verified)
    self.assertNotIn('_auth_user_id', self.client.session)
    self.assertEqual(len(mail.outbox), 1)
    self.assertEqual(mail.outbox[0].from_email, 'lgorewit@icloud.com')
    self.assertEqual(mail.outbox[0].to, ['new-user@example.com'])
    confirmation_url = self._confirmation_url(mail.outbox[0])

    mail.outbox.clear()
    response = self.client.post('/accounts/login/', {
      'login': 'new-user@example.com',
      'password': 'sufficiently-strong-password-12',
      'next': '/todo/',
    }, secure=True)

    self.assertIn(response.status_code, (200, 302))
    self.assertNotIn('_auth_user_id', self.client.session)
    self.assertFalse(EmailAddress.objects.get(pk=address.pk).verified)
    self.assertEqual(len(mail.outbox), 0)

    response = self.client.post(confirmation_url, secure=True)

    self.assertIn(response.status_code, (200, 302))
    self.assertTrue(EmailAddress.objects.get(pk=address.pk).verified)
    self.client.logout()

    response = self.client.post('/accounts/login/', {
      'login': 'new-user@example.com',
      'password': 'sufficiently-strong-password-12',
      'next': '/todo/',
    }, secure=True)

    self.assertEqual(response.status_code, 302)
    self.assertEqual(response['Location'], '/todo/')
    self.assertEqual(self.client.session['_auth_user_id'], str(user.pk))

  def test_password_reset_form_sends_email(self):
    user = get_user_model().objects.create_user(
        username='reset-user', email='reset@example.com', password='existing-password-12')
    EmailAddress.objects.create(
        user=user, email='reset@example.com', primary=True, verified=True)

    response = self.client.post('/accounts/password/reset/', {
      'email': 'reset@example.com',
    }, secure=True)

    self.assertIn(response.status_code, (200, 302))
    self.assertEqual(len(mail.outbox), 1)
    self.assertEqual(mail.outbox[0].from_email, 'lgorewit@icloud.com')
    self.assertEqual(mail.outbox[0].to, ['reset@example.com'])
    self.assertIn(
        '/accounts/password/reset/key/%s-' % int_to_base36(user.pk),
        mail.outbox[0].body)