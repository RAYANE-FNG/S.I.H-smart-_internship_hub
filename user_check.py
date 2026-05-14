from core.models import Utilisateur
u = Utilisateur.objects.get(username='alice')
print(f"Alice hash: {u.password}")
print(f"Alice is_active: {u.is_active}")
