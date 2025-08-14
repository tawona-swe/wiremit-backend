# forex/views.py
from django.db.models import F
from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from .models import Rate
from .serializers import RateSerializer, UserSerializer
from datetime import datetime

class SignUpView(generics.CreateAPIView):
    # This is the view you already created
    from django.contrib.auth.models import User
    queryset = User.objects.all()
    serializer_class = UserSerializer

class StandardPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100

class LatestRatesView(generics.ListAPIView):
    """
    API endpoint to get the latest aggregated forex rates.
    Requires authentication.
    """
    queryset = Rate.objects.order_by(F('created_at').desc())
    serializer_class = RateSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardPagination

    def get_queryset(self):
        # Filter for the most recent rate for each currency pair
        latest_rates = Rate.objects.values('base_currency', 'target_currency').order_by(
            'base_currency', 'target_currency', '-created_at'
        ).distinct('base_currency', 'target_currency')

        latest_ids = [rate['id'] for rate in latest_rates]
        return Rate.objects.filter(id__in=latest_ids).order_by('-created_at')

class HistoricalRatesView(generics.ListAPIView):
    """
    API endpoint to get historical rates for all currency pairs.
    Allows filtering by date. Requires authentication.
    """
    serializer_class = RateSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardPagination
    
    def get_queryset(self):
        date_str = self.request.query_params.get('date', None)
        queryset = Rate.objects.order_by('-created_at')
        if date_str:
            try:
                date = datetime.strptime(date_str, '%Y-%m-%d').date()
                queryset = queryset.filter(created_at__date=date)
            except ValueError:
                # Handle invalid date format, return an empty queryset
                return Rate.objects.none()
        return queryset

class SpecificCurrencyRateView(generics.RetrieveAPIView):
    """
    API endpoint to get the latest rate for a specific currency pair.
    Requires authentication.
    """
    serializer_class = RateSerializer
    permission_classes = [IsAuthenticated]
    lookup_field = 'currency'

    def get_object(self):
        currency_pair = self.kwargs['currency'].upper()
        
        # Split the currency pair (e.g., 'USD-GBP')
        if '-' in currency_pair:
            base, target = currency_pair.split('-')
            
            latest_rate = Rate.objects.filter(
                base_currency=base,
                target_currency=target
            ).order_by('-created_at').first()
            
            if not latest_rate:
                raise generics.Http404("No rates found for the specified currency pair.")

            return latest_rate
        
        raise generics.Http404("Invalid currency format. Expected format: USD-GBP")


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
