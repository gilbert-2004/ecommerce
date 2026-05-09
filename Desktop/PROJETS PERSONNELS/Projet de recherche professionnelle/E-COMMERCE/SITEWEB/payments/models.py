from django.db import models
from orders.models import Order


class Payment(models.Model):
    METHOD_CHOICES = [
        ("wave", "Wave"),
        ("orange_money", "Orange Money (Maxit)"),
        ("djamo", "Djamo"),
        ("paypal", "PayPal"),
        ("mastercard", "Mastercard / Visa"),
        ("cash", "Paiement à la livraison"),
    ]
    STATUS_CHOICES = [
        ("pending", "En attente"),
        ("success", "Succès"),
        ("failed", "Échoué"),
        ("cancelled", "Annulé"),
        ("refunded", "Remboursé"),
    ]

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="payment")
    method = models.CharField(max_length=20, choices=METHOD_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    amount = models.DecimalField(max_digits=12, decimal_places=0)
    transaction_id = models.CharField(max_length=200, blank=True)
    gateway_reference = models.CharField(max_length=200, blank=True)
    payment_url = models.URLField(blank=True)
    gateway_response = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Paiement"
        verbose_name_plural = "Paiements"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Paiement {self.get_method_display()} — {self.order}"
