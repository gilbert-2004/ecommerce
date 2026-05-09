from django.urls import path
from . import views

app_name = "payments"

urlpatterns = [
    path("paiement/traitement/<int:order_id>/<str:method>/", views.process_payment, name="process"),
    path("paiement/retour/", views.payment_return, name="return"),
    path("paiement/callback/cinetpay/", views.cinetpay_webhook, name="cinetpay_webhook"),
    path("paiement/attente/<int:order_id>/", views.payment_pending, name="pending"),
]
