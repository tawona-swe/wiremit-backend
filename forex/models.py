# forex/models.py
from django.db import models

class Rate(models.Model):
    """
    Stores the aggregated and marked-up forex rates.
    """
    base_currency = models.CharField(max_length=3)
    target_currency = models.CharField(max_length=3)
    average_rate = models.DecimalField(max_digits=18, decimal_places=8)
    markup_rate = models.DecimalField(max_digits=18, decimal_places=8)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.base_currency}/{self.target_currency} - {self.markup_rate}"

    class Meta:
        ordering = ['-timestamp']
        # Ensures you don't have duplicate rates for the same pair at the same time
        unique_together = ('base_currency', 'target_currency', 'timestamp')