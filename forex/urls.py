# forex/urls.py
from django.urls import path
from .views import (
    SignUpView,
    LatestRatesView,
    HistoricalRatesView,
    SpecificCurrencyRateView,
)

urlpatterns = [
    path('signup/', SignUpView.as_view(), name='signup'),
    path('rates/', LatestRatesView.as_view(), name='latest-rates'),
    path('rates/<str:currency>/', SpecificCurrencyRateView.as_view(), name='specific-rate'),
    path('historical/rates/', HistoricalRatesView.as_view(), name='historical-rates'),
]