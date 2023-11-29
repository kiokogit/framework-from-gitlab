from django.contrib import admin
from django.urls import path

from shared_utils.views import FetchLogs

urlpatterns = [
    path('fetch', FetchLogs.as_view()),
]
