from django.urls import path
from . import views

urlpatterns = [
    path("", views.health_check, name="health_check"),  # GET /
    path("v1/webhooks/transactions", views.webhook_transaction, name="webhook_transaction"),
    path("v1/transactions/<str:transaction_id>", views.get_transaction_status, name="get_transaction_status"),
]
