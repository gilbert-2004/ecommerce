from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Sum, Count, Q
from django.db.models.functions import TruncDay, TruncMonth
from django.http import JsonResponse, HttpResponse
from datetime import timedelta
import json
import csv

from store.models import Product, Category, ContactMessage, CustomOrderRequest
from orders.models import Order, OrderItem
from payments.models import Payment
from .models import VisitorSession, PageView


def _require_staff(view_func):
    return login_required(staff_member_required(view_func))


@login_required
@staff_member_required
def dashboard_home(request):
    now = timezone.now()
    today = now.date()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    week_start = now - timedelta(days=7)

    # Revenue stats
    revenue_today = Order.objects.filter(
        created_at__date=today, payment_status="paid"
    ).aggregate(total=Sum("total"))["total"] or 0

    revenue_month = Order.objects.filter(
        created_at__gte=month_start, payment_status="paid"
    ).aggregate(total=Sum("total"))["total"] or 0

    revenue_total = Order.objects.filter(
        payment_status="paid"
    ).aggregate(total=Sum("total"))["total"] or 0

    # Order stats
    orders_pending = Order.objects.filter(status="pending").count()
    orders_today = Order.objects.filter(created_at__date=today).count()
    orders_month = Order.objects.filter(created_at__gte=month_start).count()
    orders_total = Order.objects.count()

    # Visitor stats
    visitors_today = VisitorSession.objects.filter(visited_at__date=today).count()
    visitors_week = VisitorSession.objects.filter(visited_at__gte=week_start).count()
    visitors_month = VisitorSession.objects.filter(visited_at__gte=month_start).count()
    pageviews_today = PageView.objects.filter(viewed_at__date=today).count()

    # Conversion rate
    conversion_rate = 0
    if visitors_month > 0:
        conversion_rate = round((orders_month / visitors_month) * 100, 1)

    # Sales chart — last 30 days
    thirty_days_ago = now - timedelta(days=30)
    daily_sales = (
        Order.objects.filter(created_at__gte=thirty_days_ago, payment_status="paid")
        .annotate(day=TruncDay("created_at"))
        .values("day")
        .annotate(total=Sum("total"), count=Count("id"))
        .order_by("day")
    )
    sales_labels = [item["day"].strftime("%d/%m") for item in daily_sales]
    sales_data = [int(item["total"]) for item in daily_sales]

    # Visitor chart — last 30 days
    daily_visitors = (
        VisitorSession.objects.filter(visited_at__gte=thirty_days_ago)
        .annotate(day=TruncDay("visited_at"))
        .values("day")
        .annotate(count=Count("id"))
        .order_by("day")
    )
    visitor_labels = [item["day"].strftime("%d/%m") for item in daily_visitors]
    visitor_data = [item["count"] for item in daily_visitors]

    # Payment method breakdown
    payment_methods = (
        Payment.objects.filter(status="success")
        .values("method")
        .annotate(count=Count("id"), total=Sum("amount"))
    )
    payment_labels = [p["method"] for p in payment_methods]
    payment_data = [int(p["total"] or 0) for p in payment_methods]

    # Top products
    top_products = (
        OrderItem.objects.values("product_name")
        .annotate(total_sold=Sum("quantity"), revenue=Sum("total"))
        .order_by("-total_sold")[:5]
    )

    # Device types
    device_stats = (
        VisitorSession.objects.filter(visited_at__gte=month_start)
        .values("device_type")
        .annotate(count=Count("id"))
    )

    # Low stock alerts
    low_stock = Product.objects.filter(stock__lte=3, is_custom_order=False, is_available=True)

    # Recent orders
    recent_orders = Order.objects.order_by("-created_at")[:10]

    # Unread contacts
    unread_contacts = ContactMessage.objects.filter(is_read=False).count()

    return render(request, "dashboard/dashboard.html", {
        "revenue_today": revenue_today,
        "revenue_month": revenue_month,
        "revenue_total": revenue_total,
        "orders_pending": orders_pending,
        "orders_today": orders_today,
        "orders_month": orders_month,
        "orders_total": orders_total,
        "visitors_today": visitors_today,
        "visitors_week": visitors_week,
        "visitors_month": visitors_month,
        "pageviews_today": pageviews_today,
        "conversion_rate": conversion_rate,
        "sales_labels": json.dumps(sales_labels),
        "sales_data": json.dumps(sales_data),
        "visitor_labels": json.dumps(visitor_labels),
        "visitor_data": json.dumps(visitor_data),
        "payment_labels": json.dumps(payment_labels),
        "payment_data": json.dumps(payment_data),
        "top_products": top_products,
        "device_stats": device_stats,
        "low_stock": low_stock,
        "recent_orders": recent_orders,
        "unread_contacts": unread_contacts,
    })


@login_required
@staff_member_required
def dashboard_products(request):
    products = Product.objects.select_related("category").order_by("-created_at")
    return render(request, "dashboard/products.html", {"products": products})


@login_required
@staff_member_required
def dashboard_orders(request):
    status_filter = request.GET.get("status", "")
    orders = Order.objects.order_by("-created_at")
    if status_filter:
        orders = orders.filter(status=status_filter)
    return render(request, "dashboard/orders_list.html", {
        "orders": orders, "status_filter": status_filter,
    })


@login_required
@staff_member_required
def dashboard_order_detail(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    if request.method == "POST":
        new_status = request.POST.get("status")
        if new_status:
            order.status = new_status
            order.save()
            return redirect("dashboard:order_detail", order_id=order.pk)
    return render(request, "dashboard/order_detail.html", {"order": order})


@login_required
@staff_member_required
def dashboard_contacts(request):
    contacts = ContactMessage.objects.order_by("-created_at")
    ContactMessage.objects.filter(is_read=False).update(is_read=True)

    # Export CSV
    if request.GET.get("export") == "csv":
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = "attachment; filename=contacts-sankideco.csv"
        response.write("﻿")  # BOM UTF-8
        writer = csv.writer(response)
        writer.writerow(["Nom", "Email", "Téléphone", "Sujet", "Date"])
        for c in contacts:
            writer.writerow([c.name, c.email, c.phone, c.subject, c.created_at.strftime("%d/%m/%Y %H:%M")])
        return response

    return render(request, "dashboard/contacts.html", {"contacts": contacts})


@login_required
@staff_member_required
def dashboard_visitors(request):
    now = timezone.now()
    week_start = now - timedelta(days=7)

    sessions = VisitorSession.objects.order_by("-visited_at")[:100]
    device_stats = (
        VisitorSession.objects.filter(visited_at__gte=week_start)
        .values("device_type")
        .annotate(count=Count("id"))
    )
    top_pages = (
        PageView.objects.filter(viewed_at__gte=week_start)
        .values("page_path")
        .annotate(count=Count("id"))
        .order_by("-count")[:10]
    )

    # Hourly visits today
    today = now.date()
    hourly_views = (
        PageView.objects.filter(viewed_at__date=today)
        .extra(select={"hour": "strftime('%%H', viewed_at)"})
        .values("hour")
        .annotate(count=Count("id"))
        .order_by("hour")
    )

    return render(request, "dashboard/visitors.html", {
        "sessions": sessions,
        "device_stats": device_stats,
        "top_pages": top_pages,
        "hourly_views": hourly_views,
    })


@login_required
@staff_member_required
def dashboard_inventory(request):
    products = Product.objects.select_related("category").order_by("stock")
    low_stock = products.filter(stock__lte=5, is_custom_order=False)
    out_of_stock = products.filter(stock=0, is_custom_order=False)
    return render(request, "dashboard/inventory.html", {
        "products": products, "low_stock": low_stock, "out_of_stock": out_of_stock,
    })


@login_required
@staff_member_required
def update_stock(request, product_id):
    if request.method == "POST":
        product = get_object_or_404(Product, pk=product_id)
        new_stock = request.POST.get("stock", 0)
        try:
            product.stock = int(new_stock)
            product.save()
        except ValueError:
            pass
    return redirect("dashboard:inventory")


@login_required
@staff_member_required
def dashboard_custom_orders(request):
    custom_orders = CustomOrderRequest.objects.order_by("-created_at")
    return render(request, "dashboard/custom_orders.html", {"custom_orders": custom_orders})
