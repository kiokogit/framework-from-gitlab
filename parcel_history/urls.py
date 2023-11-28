
from django.contrib import admin
from django.urls import path

from parcel_history.views import ParcelHistoryPageView

urlpatterns = [
    path('history', ParcelHistoryPageView.as_view()),
]




