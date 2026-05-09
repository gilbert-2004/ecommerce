from django.urls import path
from . import views

app_name = "dashboard"

urlpatterns = [
    path("admin-dashboard/", views.dashboard_home, name="home"),
    path("admin-dashboard/produits/", views.dashboard_products, name="products"),
    path("admin-dashboard/commandes/", views.dashboard_orders, name="orders"),
    path("admin-dashboard/commandes/<int:order_id>/", views.dashboard_order_detail, name="order_detail"),
    path("admin-dashboard/contacts/", views.dashboard_contacts, name="contacts"),
    path("admin-dashboard/visiteurs/", views.dashboard_visitors, name="visitors"),
    path("admin-dashboard/inventaire/", views.dashboard_inventory, name="inventory"),
    path("admin-dashboard/inventaire/<int:product_id>/stock/", views.update_stock, name="update_stock"),
    path("admin-dashboard/commandes-mesure/", views.dashboard_custom_orders, name="custom_orders"),
]
