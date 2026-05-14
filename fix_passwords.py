from core.models import Utilisateur

def fix_passwords():
    print("Fixing passwords...")
    users = Utilisateur.objects.all()
    for user in users:
        if user.username == 'admin':
            user.set_password('admin')
        else:
            user.set_password('password')
        user.save()
    print("Passwords fixed! Authentication should work now.")

if __name__ == "__main__":
    fix_passwords()
