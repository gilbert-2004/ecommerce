from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import CustomerProfile


def login_view(request):
    if request.user.is_authenticated:
        return redirect("accounts:profile")

    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        try:
            user = User.objects.get(email=email)
            user = authenticate(request, username=user.username, password=password)
            if user:
                login(request, user)
                next_url = request.GET.get("next", "accounts:profile")
                return redirect(next_url)
            else:
                messages.error(request, "Email ou mot de passe incorrect.")
        except User.DoesNotExist:
            messages.error(request, "Aucun compte associé à cet email.")

    return render(request, "accounts/login.html")


def register_view(request):
    if request.user.is_authenticated:
        return redirect("accounts:profile")

    if request.method == "POST":
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        email = request.POST.get("email", "").strip()
        phone = request.POST.get("phone", "").strip()
        password = request.POST.get("password", "")
        password2 = request.POST.get("password2", "")

        if not all([first_name, last_name, email, password]):
            messages.error(request, "Veuillez remplir tous les champs obligatoires.")
        elif password != password2:
            messages.error(request, "Les mots de passe ne correspondent pas.")
        elif len(password) < 8:
            messages.error(request, "Le mot de passe doit contenir au moins 8 caractères.")
        elif User.objects.filter(email=email).exists():
            messages.error(request, "Un compte avec cet email existe déjà.")
        else:
            username = email.split("@")[0]
            base_username = username
            counter = 1
            while User.objects.filter(username=username).exists():
                username = f"{base_username}{counter}"
                counter += 1

            user = User.objects.create_user(
                username=username, email=email,
                password=password, first_name=first_name, last_name=last_name,
            )
            if phone:
                user.profile.phone = phone
                user.profile.save()
            login(request, user)
            messages.success(request, f"Bienvenue {first_name} ! Votre compte a été créé.")
            return redirect("accounts:profile")

    return render(request, "accounts/register.html")


def logout_view(request):
    logout(request)
    messages.success(request, "Vous avez été déconnecté.")
    return redirect("store:home")


@login_required
def profile_view(request):
    profile = request.user.profile

    if request.method == "POST":
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        phone = request.POST.get("phone", "").strip()
        address = request.POST.get("address", "").strip()
        city = request.POST.get("city", "").strip()

        user = request.user
        user.first_name = first_name
        user.last_name = last_name
        user.save()

        profile.phone = phone
        profile.address = address
        profile.city = city
        if request.FILES.get("profile_pic"):
            profile.profile_pic = request.FILES["profile_pic"]
        profile.save()
        messages.success(request, "Profil mis à jour avec succès.")
        return redirect("accounts:profile")

    return render(request, "accounts/profile.html", {"profile": profile})
