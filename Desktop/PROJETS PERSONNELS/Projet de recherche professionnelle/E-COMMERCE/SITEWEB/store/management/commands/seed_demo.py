from django.core.management.base import BaseCommand
from django.utils.text import slugify
from store.models import Category, Product


CATEGORIES = [
    {"name": "Mobilier", "description": "Tables, chaises, canapés en pneus recyclés"},
    {"name": "Décoration murale", "description": "Tableaux, cadres et ornements muraux"},
    {"name": "Luminaires", "description": "Lampes et suspensions artisanales"},
    {"name": "Jardinage", "description": "Pots, jardinières et mobilier de jardin"},
    {"name": "Cadeaux & Accessoires", "description": "Objets décoratifs et cadeaux uniques"},
]

PRODUCTS = [
    # Mobilier
    {"category": "Mobilier", "name": "Table basse pneu tressé", "price": 45000, "stock": 5,
     "description": "Table basse artisanale fabriquée à partir d'un pneu de camion recyclé, avec plateau en verre trempé. Pièce unique et robuste.",
     "materials": "Pneu de camion, verre trempé, corde naturelle", "dimensions": "90cm × 90cm × 40cm",
     "is_featured": True, "is_available": True},
    {"category": "Mobilier", "name": "Tabouret pneu coloré", "price": 18000, "stock": 12,
     "description": "Tabouret confortable et original fabriqué à partir d'un pneu de voiture recyclé. Disponible en plusieurs couleurs.",
     "materials": "Pneu de voiture, tissu coloré, mousse", "dimensions": "40cm × 40cm × 45cm",
     "is_featured": True, "is_available": True},
    {"category": "Mobilier", "name": "Salon 3 pièces upcycling", "price": 150000, "stock": 2,
     "description": "Ensemble salon composé d'un canapé 2 places et deux fauteuils, tous fabriqués avec des pneus recyclés et des coussins artisanaux.",
     "materials": "Pneus recyclés, bois flotté, coussins en tissu wax", "dimensions": "Canapé: 160cm × 80cm × 75cm",
     "is_featured": True, "is_available": True},
    {"category": "Mobilier", "name": "Étagère bouteilles design", "price": 35000, "stock": 8,
     "description": "Étagère murale réalisée à partir de bouteilles en verre colorées et de bois récupéré. Idéale pour la cuisine ou le salon.",
     "materials": "Bouteilles en verre, bois récupéré, ferronnerie", "dimensions": "80cm × 20cm × 120cm",
     "is_featured": False, "is_available": True},
    # Décoration murale
    {"category": "Décoration murale", "name": "Tableau pneu sculpté", "price": 25000, "stock": 6,
     "description": "Œuvre d'art murale sculptée dans un pneu de moto, représentant une scène de vie burkinabè. Pièce unique.",
     "materials": "Pneu de moto, peinture acrylique", "dimensions": "60cm × 60cm",
     "is_featured": True, "is_available": True},
    {"category": "Décoration murale", "name": "Miroir cadre bouteilles", "price": 30000, "stock": 4,
     "description": "Miroir encadré de bouteilles en verre colorées découpées en rosaces. Effet décoratif lumineux unique.",
     "materials": "Bouteilles en verre coloré, miroir, mastic", "dimensions": "80cm × 80cm",
     "is_featured": False, "is_available": True},
    {"category": "Décoration murale", "name": "Horloge pneu artisanale", "price": 15000, "stock": 10,
     "description": "Horloge murale créative découpée dans un pneu de voiture. Mécanisme à quartz fiable.",
     "materials": "Pneu de voiture, mécanisme quartz, peinture", "dimensions": "50cm × 50cm",
     "is_featured": False, "is_available": True},
    # Luminaires
    {"category": "Luminaires", "name": "Lampe suspension bouteilles", "price": 28000, "stock": 7,
     "description": "Lustre suspendu composé de 6 bouteilles en verre colorées recyclées avec ampoules LED. Crée une ambiance chaleureuse.",
     "materials": "Bouteilles en verre, câble électrique, ampoules LED", "dimensions": "Diamètre 60cm, hauteur ajustable",
     "is_featured": True, "is_available": True},
    {"category": "Luminaires", "name": "Lampe de chevet pneu", "price": 12000, "stock": 15,
     "description": "Lampe de chevet originale fabriquée avec un petit pneu de vélo transformé en base stable. Lumière douce et tamisée.",
     "materials": "Pneu de vélo, câble tissu, ampoule E14", "dimensions": "Base 20cm, hauteur 35cm",
     "is_featured": False, "is_available": True},
    # Jardinage
    {"category": "Jardinage", "name": "Jardinière pneu peint", "price": 8000, "stock": 20,
     "description": "Jardinière colorée fabriquée à partir d'un pneu de voiture retourné et peint à la main. Idéale pour fleurs et plantes aromatiques.",
     "materials": "Pneu de voiture, peinture extérieure", "dimensions": "Diamètre 60cm, profondeur 15cm",
     "is_featured": False, "is_available": True},
    {"category": "Jardinage", "name": "Pot de fleurs pneu moto", "price": 5000, "stock": 30,
     "description": "Pot à fleurs artisanal fabriqué à partir d'un pneu de moto recyclé. Résistant aux intempéries.",
     "materials": "Pneu de moto, peinture extérieure", "dimensions": "Diamètre 30cm, hauteur 20cm",
     "is_featured": False, "is_available": True},
    # Cadeaux & Accessoires
    {"category": "Cadeaux & Accessoires", "name": "Vase bouteille sculptée", "price": 6000, "stock": 25,
     "description": "Vase décoratif réalisé à partir d'une bouteille en verre gravée et peinte à la main. Pièce unique, idéale en cadeau.",
     "materials": "Bouteille en verre, peinture acrylique", "dimensions": "Hauteur 30cm",
     "is_featured": False, "is_available": True},
    {"category": "Cadeaux & Accessoires", "name": "Corbeille pneu tressé", "price": 10000, "stock": 18,
     "description": "Corbeille décorative fabriquée avec du fil de pneu recyclé tressé à la main. Idéale pour fruits ou pains.",
     "materials": "Fil de pneu recyclé", "dimensions": "Diamètre 35cm, hauteur 15cm",
     "is_featured": True, "is_available": True},
]


class Command(BaseCommand):
    help = "Charge des données de démonstration pour SANKI DECO"

    def handle(self, *args, **options):
        self.stdout.write("Création des catégories...")
        cat_map = {}
        for c in CATEGORIES:
            cat, created = Category.objects.get_or_create(
                slug=slugify(c["name"]),
                defaults={"name": c["name"], "description": c["description"]},
            )
            cat_map[c["name"]] = cat
            status = "créé" if created else "existant"
            self.stdout.write(f"  [{status}] {cat.name}")

        self.stdout.write("Création des produits...")
        for p in PRODUCTS:
            cat = cat_map.get(p["category"])
            if not cat:
                self.stdout.write(self.style.WARNING(f"  Catégorie introuvable : {p['category']}"))
                continue
            product, created = Product.objects.get_or_create(
                slug=slugify(p["name"]),
                defaults={
                    "category": cat,
                    "name": p["name"],
                    "description": p["description"],
                    "materials": p.get("materials", ""),
                    "dimensions": p.get("dimensions", ""),
                    "price": p["price"],
                    "stock": p["stock"],
                    "is_featured": p.get("is_featured", False),
                    "is_available": p.get("is_available", True),
                },
            )
            status = "créé" if created else "existant"
            self.stdout.write(f"  [{status}] {product.name} — {product.price} FCFA")

        self.stdout.write(self.style.SUCCESS(
            f"\nTerminé ! {Category.objects.count()} catégories, {Product.objects.count()} produits en base."
        ))
        self.stdout.write("Lancez le serveur : python manage.py runserver")
