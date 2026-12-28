from django.urls import include, path

urlpatterns = [
    path('todo/', include('todo.urls')),
    path('accounts/', include('allauth.urls')),
]