"""Compatibility shims for unmaintained third-party Django apps.

django-slack-oauth 1.5.0 (the latest release) imports APIs that were removed in
Django 4.0. Importing this module before Django loads the installed apps
restores equivalents so that the app keeps working on supported Django
releases.
"""

import django.conf.urls
import django.utils.encoding
from django.urls import re_path


if not hasattr(django.conf.urls, 'url'):
  django.conf.urls.url = re_path

if not hasattr(django.utils.encoding, 'python_2_unicode_compatible'):
  django.utils.encoding.python_2_unicode_compatible = lambda klass: klass
