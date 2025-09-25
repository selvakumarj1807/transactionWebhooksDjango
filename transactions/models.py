from decimal import Decimal
from django.db import models

class Transaction(models.Model):
    STATUS_PROCESSING = "PROCESSING"
    STATUS_PROCESSED  = "PROCESSED"
    STATUS_FAILED     = "FAILED"

    STATUS_CHOICES = [
        (STATUS_PROCESSING, "Processing"),
        (STATUS_PROCESSED,  "Processed"),
        (STATUS_FAILED,     "Failed"),
    ]

    transaction_id = models.CharField(max_length=255, unique=True)
    source_account  = models.CharField(max_length=255)
    destination_account = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=10)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PROCESSING)
    created_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    attempts = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.transaction_id} ({self.status})"
