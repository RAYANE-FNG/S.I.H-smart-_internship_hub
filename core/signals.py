from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from core.models import Candidature, Notification

@receiver(pre_save, sender=Candidature)
def notify_status_change(sender, instance, **kwargs):
    if instance.pk:
        try:
            old_candidature = Candidature.objects.get(pk=instance.pk)
            if old_candidature.state != instance.state:
                message = f"Your application for {instance.offre.title} has updated its status to: {instance.state}."
                Notification.objects.create(user=instance.etudiant, message=message)
        except Candidature.DoesNotExist:
            pass

@receiver(post_save, sender=Candidature)
def notify_new_application(sender, instance, created, **kwargs):
    if created:
        # Notify the company
        company = instance.offre.entreprise
        message = f"New application received from {instance.etudiant.username} for the '{instance.offre.title}' offer."
        Notification.objects.create(user=company, message=message)
