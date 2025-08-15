# forex/tasks.py
import requests
from celery import shared_task
from .models import Rate
from decimal import Decimal
import logging

# Set up logging for the Celery task
logger = logging.getLogger(__name__)

# IMPORTANT: Store API keys and URLs in environment variables, not in code!
API_SOURCES = [
    'https://api.exchangerate-api.com/v4/latest/USD',
    'https://api.frankfurter.app/latest?from=USD',
    'https://open.er-api.com/v6/latest/USD',
]

CURRENCY_PAIRS = [('USD', 'GBP'), ('USD', 'ZAR'), ('ZAR', 'GBP')]
MARKUP = Decimal('0.10')

@shared_task
def update_rates():
    all_rates = {f"{pair[0]}-{pair[1]}": [] for pair in CURRENCY_PAIRS}

    # 1. Fetch rates from all sources
    for url in API_SOURCES:
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status() # Raises an HTTPError for bad responses
            data = response.json()
            rates = data.get('rates', {})

            # Normalize and collect rates for required pairs
            if rates.get('GBP') and rates.get('ZAR'):
                # Fetch USD-GBP and USD-ZAR directly
                all_rates['USD-GBP'].append(Decimal(rates['GBP']))
                all_rates['USD-ZAR'].append(Decimal(rates['ZAR']))

                # Calculate ZAR-GBP via USD
                if rates.get('GBP') is not None and rates.get('ZAR') is not None and rates['ZAR'] != 0:
                    all_rates['ZAR-GBP'].append(Decimal(rates['GBP']) / Decimal(rates['ZAR']))

        except requests.RequestException as e:
            # Log the error gracefully
            logger.error(f"Error fetching from {url}: {e}") 
            continue # Move to the next API

    # 2. Calculate average and apply markup
    for pair_str, rates_list in all_rates.items():
        if not rates_list:
            logger.warning(f"No rates found for {pair_str}. Skipping...")
            continue

        base_currency, target_currency = pair_str.split('-')
        # Using Decimal for precise calculations
        average = sum(rates_list) / len(rates_list)
        markup_rate = average + MARKUP

        # 3. Store in the database
        Rate.objects.create(
            base_currency=base_currency,
            target_currency=target_currency,
            average_rate=average,
            markup_rate=markup_rate
        )

    logger.info("Rates updated successfully.")
    return "Rates updated successfully."
