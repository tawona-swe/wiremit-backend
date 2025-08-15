# forex/views.py
from django.db.models import F, Max, Q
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
    serializer_class = RateSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardPagination

    def get_queryset(self):
        # This approach avoids using DISTINCT ON, which is not supported by some databases.
        # It first finds the latest timestamp for each unique currency pair.
        latest_timestamps = Rate.objects.values(
            'base_currency', 'target_currency'
        ).annotate(max_timestamp=Max('timestamp'))

        # It then builds a combined filter to select the full Rate objects
        # that match the latest timestamp for each pair.
        q_conditions = Q()
        for item in latest_timestamps:
            q_conditions |= Q(
                base_currency=item['base_currency'],
                target_currency=item['target_currency'],
                timestamp=item['max_timestamp']
            )

        # If there are no rates, we return an empty queryset.
        if not q_conditions:
            return Rate.objects.none()

        # Finally, we apply the combined filter and order the results.
        return Rate.objects.filter(q_conditions).order_by('-timestamp')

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
        # FIX: Change 'created_at' to 'timestamp'
        queryset = Rate.objects.order_by('-timestamp')
        if date_str:
            try:
                date = datetime.strptime(date_str, '%Y-%m-%d').date()
                # FIX: Change 'created_at' to 'timestamp'
                queryset = queryset.filter(timestamp__date=date)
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
            # FIX: Change 'created_at' to 'timestamp'
            ).order_by('-timestamp').first()
            
            if not latest_rate:
                raise generics.Http404("No rates found for the specified currency pair.")

            return latest_rate
        
        raise generics.Http404("Invalid currency format. Expected format: USD-GBP")
