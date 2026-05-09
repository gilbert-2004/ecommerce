from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Q
from .models import Product, Category, ContactMessage, CustomOrderRequest


def home(request):
    featured = Product.objects.filter(is_featured=True, is_available=True)[:8]
    categories = Category.objects.all()
    return render(request, "store/home.html", {"featured": featured, "categories": categories})


def catalogue(request):
    products = Product.objects.filter(is_available=True)
    category_slug = request.GET.get("categorie")
    search_query = request.GET.get("q", "")
    sort = request.GET.get("tri", "recent")

    selected_category = None
    if category_slug:
        selected_category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=selected_category)

    if search_query:
        products = products.filter(Q(name__icontains=search_query) | Q(description__icontains=search_query))

    sort_map = {
        "recent": "-created_at",
        "prix_asc": "price",
        "prix_desc": "-price",
        "nom": "name",
    }
    products = products.order_by(sort_map.get(sort, "-created_at"))

    if request.headers.get("HX-Request"):
        return render(request, "store/partials/product_grid.html", {"products": products})

    return render(request, "store/catalogue.html", {
        "products": products,
        "selected_category": selected_category,
        "search_query": search_query,
        "sort": sort,
    })


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_available=True)
    Product.objects.filter(pk=product.pk).update(views_count=product.views_count + 1)
    related = Product.objects.filter(category=product.category, is_available=True).exclude(pk=product.pk)[:4]
    return render(request, "store/product_detail.html", {"product": product, "related": related})


def contact(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()
        phone = request.POST.get("phone", "").strip()
        subject = request.POST.get("subject", "").strip()
        message_text = request.POST.get("message", "").strip()

        if name and email and subject and message_text:
            ContactMessage.objects.create(
                name=name, email=email, phone=phone,
                subject=subject, message=message_text,
            )
            messages.success(request, "Votre message a été envoyé avec succès ! Nous vous répondrons bientôt.")
            return redirect("store:contact")
        else:
            messages.error(request, "Veuillez remplir tous les champs obligatoires.")

    return render(request, "store/contact.html")


def about(request):
    return render(request, "store/about.html")


def custom_order(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()
        phone = request.POST.get("phone", "").strip()
        description = request.POST.get("description", "").strip()
        budget = request.POST.get("budget", "").strip()
        ref_image = request.FILES.get("reference_image")

        if name and email and phone and description:
            CustomOrderRequest.objects.create(
                name=name, email=email, phone=phone,
                description=description, budget=budget,
                reference_image=ref_image,
            )
            messages.success(request, "Votre demande de commande sur mesure a été soumise ! Nous vous contacterons sous 48h.")
            return redirect("store:custom_order")
        else:
            messages.error(request, "Veuillez remplir tous les champs obligatoires.")

    return render(request, "store/custom_order.html")
