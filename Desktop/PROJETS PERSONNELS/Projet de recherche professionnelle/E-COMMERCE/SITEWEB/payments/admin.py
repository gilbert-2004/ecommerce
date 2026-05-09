from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ["order", "method", "status", "amount", "transaction_id", "created_at"]
    list_filter = ["method", "status"]
    search_fields = ["transaction_id", "order__shipping_name"]
    readonly_fields = ["created_at", "updated_at", "gateway_response"]
