from allauth.account.models import EmailAddress
from allauth.core.context import request_context
from allauth.socialaccount.helpers import complete_social_login
from allauth.socialaccount.models import SocialAccount, SocialApp, SocialLogin
from allauth.socialaccount.providers.google.provider import GoogleProvider
from allauth.socialaccount.providers import registry
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.contrib.messages.storage.fallback import FallbackStorage
from django.contrib.sessions.middleware import SessionMiddleware
from django.contrib.sites.models import Site
from django.test import RequestFactory, TestCase, override_settings


@override_settings(
    USE_ALLAUTH=True,
    ROOT_URLCONF='todo.tests.allauth_urls',
    AUTHENTICATION_BACKENDS=(
        'django.contrib.auth.backends.ModelBackend',
        'allauth.account.auth_backends.AuthenticationBackend',
    ),
    ACCOUNT_EMAIL_VERIFICATION='none',
    SOCIALACCOUNT_PROVIDERS={'google': {'EMAIL_AUTHENTICATION': True}},
    SOCIALACCOUNT_EMAIL_AUTHENTICATION_AUTO_CONNECT=True,
)
class SocialEmailLoginTest(TestCase):
  def test_verified_google_email_logs_into_and_connects_existing_user(self):
    email = 'existing-user@example.com'
    user = get_user_model().objects.create_user(
        username='existing-user', email=email, password='existing-password')
    EmailAddress.objects.create(user=user, email=email, primary=True, verified=True)
    app = SocialApp.objects.create(
        provider='google', name='Test Google', client_id='client-id', secret='secret')
    app.sites.add(Site.objects.get_current())
    registry.register(GoogleProvider)

    request = RequestFactory().get('/accounts/google/login/callback/', secure=True)
    request.user = AnonymousUser()
    SessionMiddleware(lambda inner_request: None).process_request(request)
    request.session.save()
    request._messages = FallbackStorage(request)

    sociallogin = SocialLogin(
        account=SocialAccount(provider='google', uid='google-user-123'),
        email_addresses=[EmailAddress(email=email, primary=True, verified=True)],
        provider=GoogleProvider(request, app=app),
    )
    sociallogin.state['next'] = '/todo/'

    with request_context(request):
      response = complete_social_login(request, sociallogin)

    self.assertEqual(response.status_code, 302)
    self.assertEqual(response['Location'], '/todo/')
    self.assertEqual(request.user.pk, user.pk)
    self.assertTrue(user.check_password('existing-password'))
    self.assertEqual(get_user_model().objects.count(), 1)
    self.assertTrue(SocialAccount.objects.filter(
        user=user, provider='google', uid='google-user-123').exists())