import uuid
from django.db import models
from django.contrib.auth.models import User
from store.models import Product


class Order(models.Model):
    STATUS_CHOICES = [
        ("pending", "En attente"),
        ("processing", "En traitement"),
        ("shipped", "Expédié"),
        ("delivered", "Livré"),
        ("cancelled", "Annulé"),
    ]
    PAYMENT_STATUS = [
        ("pending", "En attente"),
        ("paid", "Payé"),
        ("failed", "Échoué"),
        ("refunded", "Remboursé"),
    ]
    PAYMENT_METHOD = [
        ("wave", "Wave"),
        ("orange_money", "Orange Money (Maxit)"),
        ("djamo", "Djamo"),
        ("paypal", "PayPal"),
        ("mastercard", "Mastercard / Visa"),
        ("cash", "Paiement à la livraison"),
    ]

    order_number = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="orders")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS, default="pending")
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD, blank=True)

    # Shipping info
    shipping_name = models.CharField(max_length=200)
    shipping_email = models.EmailField()
    shipping_phone = models.CharField(max_length=20)
    shipping_address = models.TextField()
    shipping_city = models.CharField(max_length=100, default="Ouagadougou")

    subtotal = models.DecimalField(max_digits=12, decimal_places=0, default=0)
    shipping_cost = models.DecimalField(max_digits=10, decimal_places=0, default=0)
    total = models.DecimalField(max_digits=12, decimal_places=0, default=0)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Commande"
        verbose_name_plural = "Commandes"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Commande #{str(self.order_number)[:8].upper()}"

    def get_order_number_short(self):
        return str(self.order_number)[:8].upper()

    def save(self, *args, **kwargs):
        self.total = self.subtotal + self.shipping_cost
        super().save(*args, **kwargs)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    product_name = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=0)
    total = models.DecimalField(max_digits=12, decimal_places=0)

    class Meta:
        verbose_name = "Article commande"
        verbose_name_plural = "Articles commande"

    def __str__(self):
        return f"{self.quantity}x {self.product_name}"

    def save(self, *args, **kwargs):
        self.total = self.price * self.quantity
        super().save(*args, **kwargs)
