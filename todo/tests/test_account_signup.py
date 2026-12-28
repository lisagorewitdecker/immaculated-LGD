from unittest import mock

from cryptography.fernet import Fernet
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings


_STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
}


@override_settings(
    USE_ALLAUTH=True,
    ROOT_URLCONF='todo.tests.allauth_urls',
    AUTHENTICATION_BACKENDS=(
        'django.contrib.auth.backends.ModelBackend',
        'allauth.account.auth_backends.AuthenticationBackend',
    ),
    ACCOUNT_EMAIL_VERIFICATION='none',
    STORAGES=_STORAGES,
)
class EmailAccountFlowTest(TestCase):
  def test_signup_uses_branded_allauth_layout(self):
    response = self.client.get('/accounts/signup/', secure=True)

    self.assertEqual(response.status_code, 200)
    self.assertContains(response, 'bootstrap/4.0.0-beta.2/css/bootstrap.min.css')
    self.assertContains(response, '/static/your_logo.png')

  def test_signup_with_email_and_password_logs_user_in(self):
    response = self.client.post('/accounts/signup/', {
      'email': 'new-user@example.com',
      'password1': 'sufficiently-strong-password-12',
      'password2': 'sufficiently-strong-password-12',
      'next': '/todo/',
    }, secure=True)

    self.assertEqual(response.status_code, 302)
    self.assertEqual(response['Location'], '/todo/')
    user = get_user_model().objects.get(email='new-user@example.com')
    self.assertTrue(user.username)
    self.assertEqual(self.client.session['_auth_user_id'], str(user.pk))

  def test_duplicate_email_is_rejected(self):
    get_user_model().objects.create_user(
        username='existing-user', email='taken@example.com', password='existing-password')

    response = self.client.post('/accounts/signup/', {
      'email': 'taken@example.com',
      'password1': 'sufficiently-strong-password-12',
      'password2': 'sufficiently-strong-password-12',
      'next': '/todo/',
    }, secure=True)

    self.assertEqual(response.status_code, 200)
    self.assertEqual(get_user_model().objects.filter(email='taken@example.com').count(), 1)

  def test_login_with_email_and_password(self):
    user = get_user_model().objects.create_user(
        username='email-login-user', email='login@example.com', password='correct-password-12')

    response = self.client.post('/accounts/login/', {
      'login': 'login@example.com',
      'password': 'correct-password-12',
      'next': '/todo/',
    }, secure=True)

    self.assertEqual(response.status_code, 302)
    self.assertEqual(response['Location'], '/todo/')
    self.assertEqual(self.client.session['_auth_user_id'], str(user.pk))

  @override_settings(
      ACCOUNT_EMAIL_VERIFICATION='optional',
      EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend',
      EMAIL_ENABLED=True,
  )
  @mock.patch.dict('os.environ', {
      'FERNET_COOKIE_KEY': Fernet.generate_key().decode('ascii'),
      'FERNET_PROTOBUF_KEY': Fernet.generate_key().decode('ascii'),
  })
  def test_newly_signed_up_user_can_get_todo(self):
    self.client.post('/accounts/signup/', {
      'email': 'todo-user@example.com',
      'password1': 'sufficiently-strong-password-12',
      'password2': 'sufficiently-strong-password-12',
      'next': '/todo/',
    }, secure=True)

    response = self.client.get('/todo/', secure=True)

    self.assertEqual(response.status_code, 200)