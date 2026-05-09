from django.urls import path
from . import views

app_name = "orders"

urlpatterns = [
    path("panier/", views.cart_detail, name="cart"),
    path("panier/ajouter/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
    path("panier/retirer/<int:product_id>/", views.remove_from_cart, name="remove_from_cart"),
    path("panier/mettre-a-jour/<int:product_id>/", views.update_cart, name="update_cart"),
    path("paiement/", views.checkout, name="checkout"),
    path("paiement/confirmation/<int:order_id>/", views.order_confirmation, name="confirmation"),
    path("mon-compte/commandes/", views.my_orders, name="my_orders"),
]
