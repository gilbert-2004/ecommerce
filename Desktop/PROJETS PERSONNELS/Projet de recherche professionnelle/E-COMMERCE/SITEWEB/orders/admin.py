from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ["total"]


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["get_order_number_short", "shipping_name", "shipping_email", "shipping_phone",
                    "status", "payment_status", "payment_method", "total", "created_at"]
    list_filter = ["status", "payment_status", "payment_method"]
    list_editable = ["status"]
    search_fields = ["shipping_name", "shipping_email", "shipping_phone"]
    readonly_fields = ["order_number", "created_at", "updated_at"]
    inlines = [OrderItemInline]

    def get_order_number_short(self, obj):
        return obj.get_order_number_short()
    get_order_number_short.short_description = "N° Commande"
