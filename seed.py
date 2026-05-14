from core.models import Utilisateur, Etudiant, Entreprise, Encadrant, AdminProfile, Offre, Candidature, RoleChoices
from django.contrib.auth.hashers import make_password

print("Seeding database...")

admin, created = Utilisateur.objects.get_or_create(username="admin", defaults={
    "password": make_password("admin"),
    "role": RoleChoices.ADMIN,
    "is_staff": True,
    "is_superuser": True
})

company_user, created = Entreprise.objects.get_or_create(
    username="techcorp",
    defaults={
        "password": make_password("password"),
        "role": RoleChoices.COMPANY,
        "raison_sociale": "TechCorp Inc."
    }
)

student1, created = Etudiant.objects.get_or_create(
    username="alice",
    defaults={
        "password": make_password("password"),
        "role": RoleChoices.STUDENT,
        "competences": "Python, Django, Machine Learning, Postgres"
    }
)

student2, created = Etudiant.objects.get_or_create(
    username="bob",
    defaults={
        "password": make_password("password"),
        "role": RoleChoices.STUDENT,
        "competences": "Java, Spring Boot, MySQL"
    }
)

encadrant, created = Encadrant.objects.get_or_create(
    username="prof",
    defaults={
        "password": make_password("password"),
        "role": RoleChoices.ENCADRANT,
        "departement": "Computer Science"
    }
)

offre1, created = Offre.objects.get_or_create(
    title="Django Backend Developer",
    entreprise=company_user,
    defaults={
        "description": "We are looking for a backend developer skilled in Python, Django, REST APIs, and databases like Postgres."
    }
)

offre2, created = Offre.objects.get_or_create(
    title="Java Spring Developer",
    entreprise=company_user,
    defaults={
        "description": "Enterprise software development using Java, Spring Boot, Hibernate and MySQL."
    }
)

print("Seed complete!")
