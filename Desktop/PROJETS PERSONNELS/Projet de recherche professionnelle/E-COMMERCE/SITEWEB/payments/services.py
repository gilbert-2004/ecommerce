import requests
import uuid
from django.conf import settings


class CinetPayService:
    """
    Passerelle CinetPay — Wave, Orange Money (Maxit), Moov Money, Mastercard/Visa.
    Docs: https://docs.cinetpay.com
    """
    BASE_URL = "https://api-checkout.cinetpay.com/v2/payment"

    @classmethod
    def initiate_payment(cls, order, method="wave"):
        channel_map = {
            "wave": "WAVE",
            "orange_money": "ORANGE_MONEY",
            "mastercard": "CREDIT_CARD",
            "cash": None,
        }
        payload = {
            "apikey": settings.CINETPAY_API_KEY,
            "site_id": settings.CINETPAY_SITE_ID,
            "transaction_id": str(order.order_number),
            "amount": int(order.total),
            "currency": "XOF",
            "description": f"Commande SANKI DECO #{str(order.order_number)[:8].upper()}",
            "notify_url": settings.CINETPAY_NOTIFY_URL,
            "return_url": settings.CINETPAY_RETURN_URL,
            "customer_name": order.shipping_name,
            "customer_email": order.shipping_email,
            "customer_phone_number": order.shipping_phone,
        }
        channel = channel_map.get(method)
        if channel:
            payload["channels"] = channel

        try:
            resp = requests.post(cls.BASE_URL, json=payload, timeout=30)
            data = resp.json()
            return {
                "success": data.get("code") == "201",
                "payment_url": data.get("data", {}).get("payment_url", ""),
                "transaction_id": str(order.order_number),
                "raw": data,
            }
        except Exception as e:
            return {"success": False, "error": str(e), "raw": {}}

    @classmethod
    def verify_payment(cls, transaction_id):
        payload = {
            "apikey": settings.CINETPAY_API_KEY,
            "site_id": settings.CINETPAY_SITE_ID,
            "transaction_id": transaction_id,
        }
        try:
            resp = requests.post(
                "https://api-checkout.cinetpay.com/v2/payment/check",
                json=payload,
                timeout=30,
            )
            data = resp.json()
            return {
                "success": data.get("data", {}).get("status") == "ACCEPTED",
                "raw": data,
            }
        except Exception as e:
            return {"success": False, "error": str(e), "raw": {}}


class DjamoService:
    """
    Passerelle Djamo — carte virtuelle Djamo.
    """
    BASE_URL = "https://api.djamo.com"

    @classmethod
    def initiate_payment(cls, order):
        headers = {
            "Authorization": f"Bearer {settings.DJAMO_API_KEY}",
            "Content-Type": "application/json",
        }
        payload = {
            "amount": int(order.total),
            "currency": "XOF",
            "reference": str(order.order_number),
            "description": f"SANKI DECO #{str(order.order_number)[:8].upper()}",
            "customer": {
                "name": order.shipping_name,
                "email": order.shipping_email,
                "phone": order.shipping_phone,
            },
        }
        try:
            resp = requests.post(
                f"{settings.DJAMO_BASE_URL}/v1/payments",
                json=payload,
                headers=headers,
                timeout=30,
            )
            data = resp.json()
            return {
                "success": resp.status_code == 200,
                "payment_url": data.get("payment_url", ""),
                "transaction_id": data.get("id", str(uuid.uuid4())),
                "raw": data,
            }
        except Exception as e:
            return {"success": False, "error": str(e), "raw": {}}


class PayPalService:
    """
    PayPal REST API — pour paiements internationaux (Europe, Canada).
    """
    SANDBOX_URL = "https://api-m.sandbox.paypal.com"
    LIVE_URL = "https://api-m.paypal.com"

    @classmethod
    def _get_base_url(cls):
        return cls.SANDBOX_URL if settings.PAYPAL_MODE == "sandbox" else cls.LIVE_URL

    @classmethod
    def _get_access_token(cls):
        url = f"{cls._get_base_url()}/v1/oauth2/token"
        try:
            resp = requests.post(
                url,
                data={"grant_type": "client_credentials"},
                auth=(settings.PAYPAL_CLIENT_ID, settings.PAYPAL_CLIENT_SECRET),
                timeout=30,
            )
            return resp.json().get("access_token", "")
        except Exception:
            return ""

    @classmethod
    def create_order(cls, order):
        token = cls._get_access_token()
        if not token:
            return {"success": False, "error": "Impossible d'obtenir le token PayPal"}

        amount_usd = float(order.total) / 650  # conversion approximative FCFA -> USD
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }
        payload = {
            "intent": "CAPTURE",
            "purchase_units": [{
                "reference_id": str(order.order_number),
                "amount": {
                    "currency_code": "USD",
                    "value": f"{amount_usd:.2f}",
                },
                "description": f"SANKI DECO #{str(order.order_number)[:8].upper()}",
            }],
        }
        try:
            resp = requests.post(
                f"{cls._get_base_url()}/v2/checkout/orders",
                json=payload,
                headers=headers,
                timeout=30,
            )
            data = resp.json()
            approval_url = next(
                (link["href"] for link in data.get("links", []) if link["rel"] == "approve"),
                "",
            )
            return {
                "success": resp.status_code == 201,
                "payment_url": approval_url,
                "transaction_id": data.get("id", ""),
                "raw": data,
            }
        except Exception as e:
            return {"success": False, "error": str(e), "raw": {}}
