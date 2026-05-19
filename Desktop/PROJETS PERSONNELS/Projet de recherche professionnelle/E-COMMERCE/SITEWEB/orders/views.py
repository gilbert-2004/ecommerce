from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.http import JsonResponse
from store.models import Product
from .models import Order, OrderItem


def _get_cart(request):
    return request.session.get("cart", {})


def _save_cart(request, cart):
    request.session["cart"] = cart
    request.session.modified = True


def cart_detail(request):
    cart = _get_cart(request)
    cart_items = []
    total = 0
    for product_id, item in cart.items():
        try:
            product = Product.objects.get(pk=product_id)
            item_total = item["price"] * item["quantity"]
            total += item_total
            cart_items.append({
                "product": product,
                "quantity": item["quantity"],
                "price": item["price"],
                "total": item_total,
                "id": product_id,
            })
        except Product.DoesNotExist:
            pass
    return render(request, "orders/cart.html", {"cart_items": cart_items, "total": total})


def add_to_cart(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_available=True)
    cart = _get_cart(request)
    pid = str(product_id)

    if pid in cart:
        cart[pid]["quantity"] += 1
    else:
        cart[pid] = {
            "name": product.name,
            "price": int(product.price),
            "quantity": 1,
            "slug": product.slug,
        }

    _save_cart(request, cart)
    messages.success(request, f"« {product.name} » ajouté au panier.")

    if request.headers.get("HX-Request"):
        from django.template.loader import render_to_string
        cart_count = sum(i["quantity"] for i in cart.values())
        return JsonResponse({"cart_count": cart_count, "message": "Ajouté !"})

    return redirect(request.META.get("HTTP_REFERER", "store:catalogue"))


def remove_from_cart(request, product_id):
    cart = _get_cart(request)
    pid = str(product_id)
    if pid in cart:
        del cart[pid]
        _save_cart(request, cart)
        messages.success(request, "Article retiré du panier.")
    return redirect("orders:cart")


def update_cart(request, product_id):
    if request.method == "POST":
        cart = _get_cart(request)
        pid = str(product_id)
        quantity = int(request.POST.get("quantity", 1))
        if pid in cart:
            if quantity > 0:
                cart[pid]["quantity"] = quantity
            else:
                del cart[pid]
            _save_cart(request, cart)
    return redirect("orders:cart")


def checkout(request):
    cart = _get_cart(request)
    if not cart:
        messages.warning(request, "Votre panier est vide.")
        return redirect("orders:cart")

    cart_items = []
    subtotal = 0
    for product_id, item in cart.items():
        try:
            product = Product.objects.get(pk=product_id)
            item_total = item["price"] * item["quantity"]
            subtotal += item_total
            cart_items.append({
                "product": product,
                "quantity": item["quantity"],
                "price": item["price"],
                "total": item_total,
            })
        except Product.DoesNotExist:
            pass

    shipping_cost = 2000 if subtotal < 50000 else 0

    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()
        phone = request.POST.get("phone", "").strip()
        address = request.POST.get("address", "").strip()
        city = request.POST.get("city", "Ouagadougou").strip()
        payment_method = request.POST.get("payment_method", "cash")
        notes = request.POST.get("notes", "").strip()

        if not all([name, email, phone, address]):
            messages.error(request, "Veuillez remplir tous les champs obligatoires.")
            return render(request, "orders/checkout.html", {
                "cart_items": cart_items, "subtotal": subtotal, "shipping_cost": shipping_cost,
                "total": subtotal + shipping_cost,
            })

        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            shipping_name=name, shipping_email=email,
            shipping_phone=phone, shipping_address=address,
            shipping_city=city, payment_method=payment_method,
            subtotal=subtotal, shipping_cost=shipping_cost,
            notes=notes,
        )
        order.total = subtotal + shipping_cost
        order.save()

        for item in cart_items:
            OrderItem.objects.create(
                order=order, product=item["product"],
                product_name=item["product"].name,
                quantity=item["quantity"], price=item["price"],
            )
            if not item["product"].is_custom_order:
                Product.objects.filter(pk=item["product"].pk).update(
                    stock=max(0, item["product"].stock - item["quantity"])
                )

        if payment_method == "cash":
            order.payment_status = "pending"
            order.save()
            request.session["cart"] = {}
            request.session.modified = True
            return redirect("orders:confirmation", order_id=order.pk)

        # Redirect to payment processing
        request.session["pending_order_id"] = order.pk
        return redirect("payments:process", order_id=order.pk, method=payment_method)

    return render(request, "orders/checkout.html", {
        "cart_items": cart_items,
        "subtotal": subtotal,
        "shipping_cost": shipping_cost,
        "total": subtotal + shipping_cost,
    })


def order_confirmation(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    request.session["cart"] = {}
    request.session.modified = True
    return render(request, "orders/order_confirmation.html", {"order": order})


def my_orders(request):
    if not request.user.is_authenticated:
        return redirect("accounts:login")
    orders = Order.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "orders/my_orders.html", {"orders": orders})
