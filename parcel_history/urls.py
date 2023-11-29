
from django.contrib import admin
from django.urls import path

from parcel_history.views import ParcelHistoryPageView

app_name='parcel_history'
urlpatterns = [
    path('history', ParcelHistoryPageView.as_view()),
]




