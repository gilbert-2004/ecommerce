from django.contrib import admin
from .models import Category, Product, ProductImage, ContactMessage, CustomOrderRequest


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 3


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "created_at"]
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "price", "stock", "is_available", "is_featured", "views_count"]
    list_filter = ["category", "is_available", "is_featured", "is_custom_order"]
    list_editable = ["price", "stock", "is_available", "is_featured"]
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ["name", "description"]
    inlines = [ProductImageInline]


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ["name", "email", "phone", "subject", "is_read", "created_at"]
    list_filter = ["is_read"]
    list_editable = ["is_read"]
    search_fields = ["name", "email", "phone"]
    readonly_fields = ["created_at"]


@admin.register(CustomOrderRequest)
class CustomOrderRequestAdmin(admin.ModelAdmin):
    list_display = ["name", "email", "phone", "status", "created_at"]
    list_filter = ["status"]
    list_editable = ["status"]
