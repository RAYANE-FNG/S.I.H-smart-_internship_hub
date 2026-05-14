from django.db import models
from django.contrib.auth.models import AbstractUser


class RoleChoices(models.TextChoices):
    STUDENT = 'STUDENT', 'Student'
    COMPANY = 'COMPANY', 'Company'
    ADMIN = 'ADMIN', 'Admin'
    ENCADRANT = 'ENCADRANT', 'Encadrant'

class ConventionStatusChoices(models.TextChoices):
    PENDING    = 'PENDING',    'En attente'
    VALIDATED  = 'VALIDATED',  'Validée'
    REJECTED   = 'REJECTED',   'Refusée'

class Utilisateur(AbstractUser):
    role = models.CharField(
        max_length=15,
        choices=RoleChoices.choices,
        default=RoleChoices.STUDENT
    )
    is_approved = models.BooleanField(
        default=True,
        verbose_name='Compte approuvé',
        help_text='Désactivez pour bloquer l\'accès au compte'
    )

class Etudiant(Utilisateur):
    competences = models.TextField(blank=True)
    cv_document = models.FileField(upload_to='cvs/', null=True, blank=True)

    def save(self, *args, **kwargs):
        self.role = RoleChoices.STUDENT
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = 'Etudiant'
        verbose_name_plural = 'Etudiants'

class Entreprise(Utilisateur):
    raison_sociale = models.CharField(max_length=255)

    class Meta:
        verbose_name = 'Entreprise'
        verbose_name_plural = 'Entreprises'

class Encadrant(Utilisateur):
    departement = models.CharField(max_length=255)

    class Meta:
        verbose_name = 'Encadrant'
        verbose_name_plural = 'Encadrants'

class AdminProfile(Utilisateur):
    class Meta:
        verbose_name = 'Admin'
        verbose_name_plural = 'Admins'

class Offre(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    entreprise = models.ForeignKey(Entreprise, on_delete=models.CASCADE, related_name='offres')
    date_publication = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['entreprise', 'date_publication']),
            models.Index(fields=['title']),
        ]

    def __str__(self):
        return f"{self.title} - {self.entreprise.raison_sociale}"

class CandidatureStateChoices(models.TextChoices):
    PENDING = 'PENDING', 'Pending'
    ACCEPTED = 'ACCEPTED', 'Accepted'
    REFUSED = 'REFUSED', 'Refused'
    IN_PROGRESS = 'IN_PROGRESS', 'In Progress'
    COMPLETED = 'COMPLETED', 'Completed'

class Candidature(models.Model):
    etudiant = models.ForeignKey(Etudiant, on_delete=models.CASCADE, related_name='candidatures')
    offre = models.ForeignKey(Offre, on_delete=models.CASCADE, related_name='candidatures')
    encadrant = models.ForeignKey(Encadrant, on_delete=models.SET_NULL, null=True, blank=True, related_name='supervisees')
    state = models.CharField(
        max_length=20,
        choices=CandidatureStateChoices.choices,
        default=CandidatureStateChoices.PENDING
    )
    date_candidature = models.DateTimeField(auto_now_add=True)
    note = models.FloatField(null=True, blank=True)
    feedback = models.TextField(null=True, blank=True)
    company_feedback = models.TextField(null=True, blank=True, verbose_name="Company Evaluation")
    rapport_final = models.FileField(upload_to='rapports/', null=True, blank=True, verbose_name="Final Internship Report")
    # Convention validation by encadrant
    convention_status = models.CharField(
        max_length=15,
        choices=ConventionStatusChoices.choices,
        default=ConventionStatusChoices.PENDING,
        verbose_name='Statut convention'
    )
    convention_comment = models.TextField(null=True, blank=True, verbose_name='Commentaire convention')

    class Meta:
        indexes = [
            models.Index(fields=['etudiant', 'state']),
            models.Index(fields=['offre', 'state']),
            models.Index(fields=['date_candidature']),
        ]

    def __str__(self):
        return f"Candidature: {self.etudiant.username} -> {self.offre.title} ({self.state})"

class Notification(models.Model):
    user = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='notifications')
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=['user', '-created_at']),
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f"To {self.user.username}: {self.message}"
