from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse
from orders.models import Order
from .models import Payment
from .services import CinetPayService, DjamoService, PayPalService


def process_payment(request, order_id, method):
    order = get_object_or_404(Order, pk=order_id)

    cinetpay_methods = ["wave", "orange_money", "mastercard"]

    if method in cinetpay_methods:
        result = CinetPayService.initiate_payment(order, method)
    elif method == "djamo":
        result = DjamoService.initiate_payment(order)
    elif method == "paypal":
        result = PayPalService.create_order(order)
    else:
        messages.error(request, "Méthode de paiement non reconnue.")
        return redirect("orders:checkout")

    payment, _ = Payment.objects.get_or_create(order=order, defaults={
        "method": method,
        "amount": order.total,
    })
    payment.method = method
    payment.gateway_response = result.get("raw", {})
    payment.transaction_id = result.get("transaction_id", "")

    if result.get("success") and result.get("payment_url"):
        payment.payment_url = result["payment_url"]
        payment.status = "pending"
        payment.save()
        return redirect(result["payment_url"])
    else:
        payment.status = "failed"
        payment.save()
        return render(request, "payments/payment_pending.html", {
            "order": order, "method": method, "error": result.get("error", ""),
        })


def payment_return(request):
    transaction_id = request.GET.get("transaction_id") or request.POST.get("transaction_id", "")
    try:
        payment = Payment.objects.get(transaction_id=transaction_id)
        result = CinetPayService.verify_payment(transaction_id)
        if result["success"]:
            payment.status = "success"
            payment.order.payment_status = "paid"
            payment.order.save()
        payment.save()
        request.session["cart"] = {}
        request.session.modified = True
        return redirect("orders:confirmation", order_id=payment.order.pk)
    except Payment.DoesNotExist:
        messages.error(request, "Paiement introuvable.")
        return redirect("store:home")


@csrf_exempt
def cinetpay_webhook(request):
    if request.method == "POST":
        import json
        try:
            data = json.loads(request.body)
            transaction_id = data.get("cpm_trans_id", "")
            status = data.get("cpm_result", "")
            try:
                payment = Payment.objects.get(transaction_id=transaction_id)
                if status == "00":
                    payment.status = "success"
                    payment.order.payment_status = "paid"
                    payment.order.save()
                else:
                    payment.status = "failed"
                payment.gateway_response = data
                payment.save()
            except Payment.DoesNotExist:
                pass
        except Exception:
            pass
    return HttpResponse("OK")


def payment_pending(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    return render(request, "payments/payment_pending.html", {"order": order})
