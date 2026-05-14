from django.contrib import admin
from .models import Utilisateur, Etudiant, Entreprise, Encadrant, AdminProfile, Offre, Candidature

admin.site.register(Utilisateur)
admin.site.register(Etudiant)
admin.site.register(Entreprise)
admin.site.register(Encadrant)
admin.site.register(AdminProfile)
admin.site.register(Offre)
admin.site.register(Candidature)
