"""
Django settings for immaculater project on Heroku. For more info, see:
https://github.com/heroku/heroku-django-template

For more information on this file, see
https://docs.djangoproject.com/en/1.10/topics/settings/

For the full list of settings and their values, see
https://docs.djangoproject.com/en/1.10/ref/settings/
"""

import datetime
import os
import warnings
import dj_database_url
import sentry_sdk

from sentry_sdk.integrations.django import DjangoIntegration

from django.core.exceptions import ImproperlyConfigured
from django.core.management.utils import get_random_secret_key
from django.urls import reverse_lazy

from immaculater import compat  # noqa: F401 (must be imported before INSTALLED_APPS are loaded)
from immaculater import jwt


# Build paths inside the project like this: os.path.join(BASE_DIR, ...)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))


# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/1.10/howto/deployment/checklist/ TODO(chandler)

# SECURITY WARNING: don't run with debug turned on in production!
# Using 'heroku local web'? Create a file ../.env with a line 'DJANGO_DEBUG="True"'.
DEBUG = os.environ.get('DJANGO_DEBUG') == "True"

# SECURITY WARNING: keep the secret key used in production secret!
# Create a line DJANGO_SECRET_KEY=mysecretkey in your ../.env file for 'heroku local web' to see this. Use 'heroku config:set DJANGO_SECRET_KEY=secretkey' to affect it in production.
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY')
if not SECRET_KEY:
    if os.environ.get('DYNO'):  # Heroku sets DYNO; never run production with an unknown or published key.
        raise ImproperlyConfigured('The DJANGO_SECRET_KEY environment variable must be set.')
    # Local development and tests: use an ephemeral key. Sessions and JWTs will not survive a restart.
    warnings.warn('DJANGO_SECRET_KEY is not set; using a random, ephemeral secret key.')
    SECRET_KEY = get_random_secret_key()

# Application definition

INSTALLED_APPS = [
    'todo.apps.TodoConfig',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.sites',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    # Disable Django's own staticfiles handling in favour of WhiteNoise, for
    # greater consistency between gunicorn and `./manage.py runserver`. See:
    # http://whitenoise.evans.io/en/stable/django.html#using-whitenoise-in-development
    'whitenoise.runserver_nostatic',
    'django.contrib.staticfiles',
    'django_slack_oauth',
    'allauth',
    'allauth.account',
    'allauth.socialaccount',
]
USE_ALLAUTH = os.environ.get("USE_ALLAUTH", "True") == "True"
if USE_ALLAUTH:
    INSTALLED_APPS += [
        # TODO(chandler37): remove the old slack auth? Update the slash command
        # to use the allauth socialaccount models to authenticate?
        'allauth.socialaccount.providers.amazon',
        'allauth.socialaccount.providers.discord',
        'allauth.socialaccount.providers.facebook',
        'allauth.socialaccount.providers.google',
        'allauth.socialaccount.providers.apple',
        'allauth.socialaccount.providers.slack',
    ]

SITE_ID = 1

MIDDLEWARE = [
    'todo.middleware.exception_middleware.ExceptionMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'allauth.account.middleware.AccountMiddleware',  # required by django-allauth>=0.56
]

ROOT_URLCONF = 'immaculater.urls'

AUTHENTICATION_BACKENDS = (
    # Needed to login by username in Django admin, regardless of `allauth`
    'django.contrib.auth.backends.ModelBackend',
)
if USE_ALLAUTH:
    AUTHENTICATION_BACKENDS += (
        # `allauth` specific authentication methods, such as login by e-mail
        'allauth.account.auth_backends.AuthenticationBackend',
    )

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'todo.context_processors.basics',
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
            'debug': DEBUG,
        },
    },
]

WSGI_APPLICATION = 'immaculater.wsgi.application'


# Database
# https://docs.djangoproject.com/en/1.10/ref/settings/#databases

# TODO(chandler37): Test that ATOMIC_REQUESTS is working.
#
# If you don't think you need transactions, run multiple django servers against the same database and run many clients
# in parallel all trying to add actions with unique Action.Common.Metadata.Name fields. Record which ones the django
# app said succeeded and then stop writing and read and make sure all the actions you added are there. Without txns,
# you'll see that some updates make it to the database but are then overwritten.
#
# TODO(chandler37): We further need row locking like select_for_update provides. Atomicity may not be sufficient if we
# read v1, someone else writes v2, and we write a delta of v1 as v3, removing the delta from v1 to v2.
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': os.path.join(BASE_DIR, 'db.sqlite3'),
        'ATOMIC_REQUESTS': True,
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Internationalization
# https://docs.djangoproject.com/en/1.10/topics/i18n/

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

DEFAULT_AUTO_FIELD = 'django.db.models.AutoField'

# Update database configuration with $DATABASE_URL.
db_from_env = dj_database_url.config(conn_max_age=500)
DATABASES['default'].update(db_from_env)

# Honor the 'X-Forwarded-Proto' header for request.is_secure()
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_BROWSER_XSS_FILTER = True
if not DEBUG:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_SSL_REDIRECT = True
    SECURE_HSTS_SECONDS = 31536000
X_FRAME_OPTIONS = "DENY"

ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get(
        'DJANGO_ALLOWED_HOSTS', 'localhost,127.0.0.1,[::1]').split(',')
    if host.strip()
]

# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/1.10/howto/static-files/

STATIC_ROOT = os.path.join(PROJECT_ROOT, 'staticfiles')
STATIC_URL = '/static/'

# Extra places for collectstatic to find static files.
STATICFILES_DIRS = [
    os.path.join(PROJECT_ROOT, 'static'),
]

# Simplified static file serving.
# https://warehouse.python.org/project/whitenoise/
STORAGES = {
    'default': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
    },
    'staticfiles': {
        'BACKEND': 'whitenoise.storage.CompressedManifestStaticFilesStorage',
    },
}

LOGOUT_REDIRECT_URL = '/todo'

SLACK_CLIENT_ID = os.environ.get('SLACK_CLIENT_ID')
SLACK_CLIENT_SECRET = os.environ.get('SLACK_CLIENT_SECRET')
SLACK_SCOPE = 'identify'
SLACK_SUCCESS_REDIRECT_URL = reverse_lazy('home')
SLACK_PIPELINES = [
    # 'todo.pipelines.debug_oauth_request',
    'todo.pipelines.register_user',
]


def _socialaccount_providers(environ):
    providers = {}
    slack_client_id = environ.get('ALLAUTH_SLACK_CLIENT_ID')
    if slack_client_id:
        providers['slack'] = {
            'APP': {
                'client_id': slack_client_id,
                'secret': environ.get('ALLAUTH_SLACK_SECRET', ''),
            },
        }

    google_client_id = environ.get('ALLAUTH_GOOGLE_CLIENT_ID')
    google_secret = environ.get('ALLAUTH_GOOGLE_SECRET')
    if google_client_id and google_secret:
        providers['google'] = {
            'APP': {
                'client_id': google_client_id,
                'secret': google_secret,
            },
            'SCOPE': ['profile', 'email'],
            'EMAIL_AUTHENTICATION': True,
        }

    apple_client_id = environ.get('ALLAUTH_APPLE_CLIENT_ID')
    apple_key_id = environ.get('ALLAUTH_APPLE_KEY_ID')
    apple_team_id = environ.get('ALLAUTH_APPLE_TEAM_ID')
    apple_private_key = environ.get('ALLAUTH_APPLE_PRIVATE_KEY')
    if apple_client_id and apple_key_id and apple_team_id and apple_private_key:
        providers['apple'] = {
            'APP': {
                'client_id': apple_client_id,
                'secret': apple_key_id,
                'key': apple_team_id,
                'settings': {
                    'certificate_key': apple_private_key.replace('\\n', '\n'),
                },
            },
            'EMAIL_AUTHENTICATION': True,
        }

    return providers


SOCIALACCOUNT_PROVIDERS = _socialaccount_providers(os.environ)
SOCIALACCOUNT_EMAIL_AUTHENTICATION_AUTO_CONNECT = True
ACCOUNT_LOGIN_METHODS = {'username', 'email'}
ACCOUNT_SIGNUP_FIELDS = ['email*', 'password1*', 'password2*']
ACCOUNT_UNIQUE_EMAIL = True
SOCIALACCOUNT_LOGIN_ON_GET = False
LOGIN_URL = '/todo/login'
LOGIN_REDIRECT_URL = '/todo/'


if os.environ.get('MEMCACHEDCLOUD_SERVERS'):
    CACHES = {
        'default': {
            'BACKEND': 'django_bmemcached.memcached.BMemcached',
            'LOCATION': os.environ.get('MEMCACHEDCLOUD_SERVERS').split(','),
            'OPTIONS': {
                'username': os.environ.get('MEMCACHEDCLOUD_USERNAME'),
                'password': os.environ.get('MEMCACHEDCLOUD_PASSWORD')
            }
        }
    }
else:
    if not DEBUG and SLACK_CLIENT_ID is not None:
        raise Exception('You must use memcached/redis or the Slack OAuth integration will break (deny sign ups/sign ins) because its state machine uses the django cache.')

if DEBUG:
    LOGGING = {
        'version': 1,
        'handlers': {
            'console': {
                'level': 'DEBUG',
                'class': 'logging.StreamHandler',
            },
        },
        'loggers': {
            'django.request': {
                'handlers': ['console'],
                'propagate': True,
                'level': 'DEBUG',
            }
        },
    }

EMAIL_ENABLED = bool(os.environ.get('SENDGRID_API_KEY') or os.environ.get('EMAIL_HOST'))
if os.environ.get('SENDGRID_API_KEY'):
    EMAIL_BACKEND = 'sendgrid_backend.SendgridBackend'
    SENDGRID_API_KEY = os.environ['SENDGRID_API_KEY']
    SENDGRID_SANDBOX_MODE_IN_DEBUG = True
elif os.environ.get('EMAIL_HOST'):
    EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
    EMAIL_HOST = os.environ['EMAIL_HOST']
    EMAIL_PORT = int(os.environ.get('EMAIL_PORT', '587'))
    EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER', '')
    EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD', '')
    EMAIL_USE_TLS = os.environ.get('EMAIL_USE_TLS', 'True') == 'True'
else:
    EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
ACCOUNT_EMAIL_VERIFICATION = 'mandatory' if EMAIL_ENABLED else 'none'
ACCOUNT_LOGIN_ON_EMAIL_CONFIRMATION = True
DEFAULT_FROM_EMAIL = os.environ.get('DEFAULT_FROM_EMAIL', 'noreply@localhost')

JWT_PAYLOAD_HANDLER = jwt.jwt_payload_handler
JWT_ENCODE_HANDLER = jwt.jwt_encode_handler
JWT_DECODE_HANDLER = jwt.jwt_decode_handler

JWT_EXPIRATION_DELTA = datetime.timedelta(seconds=60 * 60 * 24)

if os.environ.get("SENTRY_DSN"):
  sentry_sdk.init(
      dsn=os.environ.get("SENTRY_DSN"),
      integrations=[DjangoIntegration()]
  )
