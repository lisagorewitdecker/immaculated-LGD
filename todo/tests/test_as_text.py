import os
from unittest import mock

from cryptography.fernet import Fernet
from django.contrib.auth.models import User
from django.test import TestCase


@mock.patch.dict(os.environ, {'FERNET_PROTOBUF_KEY': Fernet.generate_key().decode('ascii')})
class AsTextTest(TestCase):
  def setUp(self):
    self.client.force_login(User.objects.create_user('textuser', password='unused-password'))

  def test_txt_without_view_filter(self):
    response = self.client.get('/todo/txt', secure=True)

    self.assertEqual(response.status_code, 200)
    self.assertEqual(response['Content-Type'], 'text/plain;charset=utf-8')
    self.assertIn('inbox', response.content.decode('utf-8'))

  def test_txt_with_view_filter(self):
    response = self.client.get('/todo/txt.all', secure=True)

    self.assertEqual(response.status_code, 200)
    self.assertIn('inbox', response.content.decode('utf-8'))
