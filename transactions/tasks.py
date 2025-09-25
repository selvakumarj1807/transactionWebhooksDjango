import time
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from django.utils import timezone
from django.db import transaction as db_transaction
from .models import Transaction

# Module-level executor reused across requests.
executor = ThreadPoolExecutor(max_workers=6)

def _process_transaction_db(tx_pk):
    """Internal function that runs in a worker thread."""
    try:
        tx = Transaction.objects.get(pk=tx_pk)
    except Transaction.DoesNotExist:
        return

    # Simulate external API / delay
    time.sleep(30)  # requirement: 30-second delay to simulate external call

    # mark as processed
    tx.attempts = tx.attempts + 1
    tx.status = Transaction.STATUS_PROCESSED
    tx.processed_at = timezone.now()
    tx.save()

def submit_processing(tx_pk):
    """Public: submit a processing job to executor."""
    executor.submit(_process_transaction_db, tx_pk)
