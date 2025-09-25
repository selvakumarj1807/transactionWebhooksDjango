import json
from decimal import Decimal
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.db import IntegrityError, transaction as db_transaction
from django.utils import timezone
from .models import Transaction
from .tasks import submit_processing

@csrf_exempt
def health_check(request):
    if request.method != "GET":
        return JsonResponse({"detail": "Method not allowed"}, status=405)
    return JsonResponse({
        "status": "HEALTHY",
        "current_time": timezone.now().isoformat(),
    })

@csrf_exempt
def webhook_transaction(request):
    """
    POST /v1/webhooks/transactions
    Accept JSON body with transaction_id, source_account, destination_account, amount, currency
    Return 202 immediately.
    """
    if request.method != "POST":
        return JsonResponse({"detail": "Method not allowed"}, status=405)

    try:
        payload = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"detail": "Invalid JSON"}, status=400)

    required = ["transaction_id", "source_account", "destination_account", "amount", "currency"]
    if not all(k in payload for k in required):
        return JsonResponse({"detail": "Missing fields"}, status=400)

    txn_id = payload["transaction_id"]
    source = payload["source_account"]
    dest = payload["destination_account"]
    # Convert amount safely
    try:
        amount = Decimal(str(payload["amount"]))
    except Exception:
        return JsonResponse({"detail": "Invalid amount"}, status=400)
    currency = payload["currency"]

    # Create or fetch existing atomically - ensures idempotency
    created = False
    try:
        with db_transaction.atomic():
            tx = Transaction.objects.create(
                transaction_id=txn_id,
                source_account=source,
                destination_account=dest,
                amount=amount,
                currency=currency,
                status=Transaction.STATUS_PROCESSING,
            )
            created = True
    except IntegrityError:
        # Already exists (duplicate webhook). Fetch existing row.
        tx = Transaction.objects.get(transaction_id=txn_id)

    # If it was just created, submit background processing.
    # If it already existed, don't create a second processing job.
    if created:
        # Submit background job and return quickly
        submit_processing(tx.pk)

    # Must return 202 and respond fast
    return HttpResponse(status=202)

def get_transaction_status(request, transaction_id):
    """
    GET /v1/transactions/{transaction_id}
    """
    try:
        tx = Transaction.objects.get(transaction_id=transaction_id)
    except Transaction.DoesNotExist:
        return JsonResponse({"detail": "Not found"}, status=404)

    return JsonResponse({
        "transaction_id": tx.transaction_id,
        "source_account": tx.source_account,
        "destination_account": tx.destination_account,
        "amount": float(tx.amount),
        "currency": tx.currency,
        "status": tx.status,
        "created_at": tx.created_at.isoformat(),
        "processed_at": tx.processed_at.isoformat() if tx.processed_at else None,
    })
