from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings


@override_settings(
    USE_ALLAUTH=True,
    ROOT_URLCONF='todo.tests.allauth_urls',
    AUTHENTICATION_BACKENDS=(
        'django.contrib.auth.backends.ModelBackend',
        'allauth.account.auth_backends.AuthenticationBackend',
    ),
    ACCOUNT_EMAIL_VERIFICATION='none',
)
class EmailAccountFlowTest(TestCase):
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