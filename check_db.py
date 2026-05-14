from core.models import Utilisateur
print("Users in DB:", list(Utilisateur.objects.values_list('username', flat=True)))
