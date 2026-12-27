from django.conf import settings
from django.urls import re_path

from . import views

urlpatterns = [
    re_path(r'^$', views.home, name='home'),
    re_path(r'^home$', views.home, name='home'),
    re_path(r'^fivehundred1423457234$', views.five_hundred, name='five_hundred'),
    re_path(r'^account$', views.account, name='account'),
    re_path(r'^cli$', views.update_todolist, name='update_todolist'),
    re_path(r'^view/(?P<slug>.*)$', views.view, name='view'),
    re_path(r'^action/(?P<uid>-?\d+)$', views.action, name='action'),
    re_path(r'^context/(?P<uid>-?\d+)$', views.context, name='context'),
    re_path(r'^contexts$', views.contexts, name='contexts'),
    re_path(r'^dl$', views.dl, name='dl'),
    re_path(r'^weekly_review$', views.weekly_review, name='weekly_review'),
    re_path(r'^about$', views.about, name='about'),
    re_path(r'^share$', views.share, name='share'),
    re_path(r'^shortcuts$', views.shortcuts, name='shortcuts'),
    re_path(r'^project/(?P<uid>-?\d+)$', views.project, name='project'),
    re_path(r'^projects$', views.projects, name='projects'),
    re_path(r'^api$', views.api, name='api'),
    re_path(r'^slackapi$', views.slackapi, name='slackapi'),
    re_path(r'^help$', views.help, name='help'),
    re_path(r'^login$', views.login, name='login'),
    re_path(r'^txt(\.(?P<the_view_filter>.*)|)$', views.as_text, name='as_text'),
    re_path(r'^text$', views.as_text2, name='as_text2'),
    re_path(r'^search$', views.search, name='search'),
    re_path(r'^privacy.html$', views.privacy, name='privacy'),
    re_path(r'^v1/create_jwt$', views.create_jwt, name='create_jwt'),
    re_path(r'^mergeprotobufs$', views.mergeprotobufs, name='mergeprotobufs'),
]

if settings.USE_ALLAUTH:
    urlpatterns.append(
        re_path(r'^discordapi$', views.discordapi, name='discordapi'))
