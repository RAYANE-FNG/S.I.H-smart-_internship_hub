from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import View
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import HttpResponse, HttpResponseForbidden, JsonResponse
from django.contrib import messages
from django.contrib.auth import login, authenticate
from django.db.models import Q, Count, Avg
from django.utils import timezone
from datetime import timedelta

from core.models import (
    RoleChoices, Candidature, Offre, CandidatureStateChoices,
    Utilisateur, Etudiant, Entreprise, Encadrant, Notification,
    ConventionStatusChoices
)
from core.services import rank_offers_for_student, generate_convention_pdf

# ─────────────────────────────────────────────
# Mixins / helpers partagés
# ─────────────────────────────────────────────

class AdminRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Restreint l'accès aux utilisateurs avec le rôle ADMIN."""
    def test_func(self):
        return self.request.user.role == RoleChoices.ADMIN

class EncadrantRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.role == RoleChoices.ENCADRANT

class CompanyRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.role == RoleChoices.COMPANY

class StudentRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.role == RoleChoices.STUDENT

class SignUpView(View):
    def get(self, request):
        return render(request, 'registration/signup.html')

    def post(self, request):
        email = (request.POST.get('email') or '').strip().lower()
        password = request.POST.get('password')
        role = request.POST.get('role')
        
        if not email:
            messages.error(request, 'Email is required')
            return redirect('signup')

        if Utilisateur.objects.filter(email__iexact=email).exists():
            messages.error(request, 'Email already exists')
            return redirect('signup')
            
        if role == RoleChoices.STUDENT:
            user = Etudiant.objects.create_user(
                username=email,
                email=email,
                password=password,
                role=role,
                competences=""
            )
        elif role == RoleChoices.COMPANY:
            user = Entreprise.objects.create_user(
                username=email,
                email=email,
                password=password,
                role=role,
                raison_sociale=email
            )
        elif role == RoleChoices.ENCADRANT:
            user = Encadrant.objects.create_user(
                username=email,
                email=email,
                password=password,
                role=role,
                departement="General"
            )
        else:
            messages.error(request, 'Invalid role selected')
            return redirect('signup')
            
        login(request, user)
        return redirect('dashboard')

class EmailLoginView(View):
    def get(self, request):
        return render(request, 'registration/login.html')

    def post(self, request):
        email = (request.POST.get('email') or '').strip().lower()
        password = request.POST.get('password')

        if not email or not password:
            return render(request, 'registration/login.html', {
                'form_errors': True
            })

        user = authenticate(request, username=email, password=password)
        if user is None:
            return render(request, 'registration/login.html', {
                'form_errors': True
            })

        login(request, user)
        return redirect('dashboard')

class DashboardDispatcher(LoginRequiredMixin, View):
    def get(self, request, *args, **kwargs):
        user = request.user
        notifications = Notification.objects.filter(user=user)
        unread_count = notifications.filter(is_read=False).count()
        context = {
            'role': user.role,
            'notifications': notifications,
            'unread_count': unread_count
        }
        
        if user.role == RoleChoices.STUDENT:
            # Show application status and ranked offers
            candidatures = Candidature.objects.filter(etudiant=user.etudiant)
            offres = Offre.objects.all()
            ranked_offers = rank_offers_for_student(user.etudiant, offres)
            all_encadrants = Encadrant.objects.all()
            context['candidatures'] = candidatures
            context['ranked_offers'] = ranked_offers
            context['all_encadrants'] = all_encadrants
        elif user.role == RoleChoices.COMPANY:
            # Show applications for company's offers
            candidatures = Candidature.objects.filter(offre__entreprise=user.entreprise)
            my_offers = Offre.objects.filter(entreprise=user.entreprise)
            context['candidatures'] = candidatures
            context['my_offers'] = my_offers
            context['company_pending_count'] = candidatures.filter(state=CandidatureStateChoices.PENDING).count()
        elif user.role == RoleChoices.ENCADRANT:
            # Show only candidatures assigned to this encadrant
            candidatures = Candidature.objects.filter(encadrant=user.encadrant)
            context['candidatures'] = candidatures
            context['enc_total'] = candidatures.count()
            context['enc_graded'] = candidatures.filter(state=CandidatureStateChoices.COMPLETED).count()
            context['enc_in_progress'] = candidatures.filter(state=CandidatureStateChoices.IN_PROGRESS).count()
            context['enc_pending_grade'] = candidatures.filter(
                state=CandidatureStateChoices.IN_PROGRESS, note__isnull=True
            ).count()
        elif user.role == RoleChoices.ADMIN:
            return redirect('admin_dashboard')
            
        return render(request, 'core/dashboard.html', context)

class ExamineApplicationView(LoginRequiredMixin, UserPassesTestMixin, View):
    """Company interface to accept or refuse applications"""
    def test_func(self):
        return self.request.user.role == RoleChoices.COMPANY

    def post(self, request, pk, action):
        candidature = get_object_or_404(Candidature, pk=pk)
        
        if candidature.offre.entreprise != request.user.entreprise:
            return HttpResponseForbidden("Not your offer.")

        if action == 'accept':
            candidature.state = CandidatureStateChoices.ACCEPTED
            messages.success(request, "Candidature Accepted")
        elif action == 'refuse':
            candidature.state = CandidatureStateChoices.REFUSED
            messages.success(request, "Candidature Refused")
            
        candidature.save()
        return redirect('dashboard')

class GradeInternshipView(LoginRequiredMixin, UserPassesTestMixin, View):
    """Encadrant view to grade and feedback"""
    def test_func(self):
        return self.request.user.role == RoleChoices.ENCADRANT

    def post(self, request, pk):
        candidature = get_object_or_404(Candidature, pk=pk, encadrant=request.user.encadrant)

        if not candidature.rapport_final:
            messages.error(request, "You cannot grade this student until they submit their final internship report.")
            return redirect('dashboard')

        note = request.POST.get('note')
        feedback = request.POST.get('feedback')
        
        if note:
            candidature.note = float(note)
        if feedback:
            candidature.feedback = feedback
        
        candidature.state = CandidatureStateChoices.COMPLETED
        candidature.save()

        # Notify the student of their final grade
        Notification.objects.create(
            user=candidature.etudiant,
            message=(
                f"Your internship at {candidature.offre.entreprise.raison_sociale} has been evaluated. "
                f"Final Grade: {candidature.note}/20. "
                f"Feedback: \"{candidature.feedback or 'See supervisor for details'}\""
            )
        )
        messages.success(request, f"Internship graded. {candidature.etudiant.username} has been notified.")
        return redirect('dashboard')

class DownloadConventionView(LoginRequiredMixin, View):
    """Student and Company can download the PDF if Accepted"""
    def get(self, request, pk):
        candidature = get_object_or_404(Candidature, pk=pk)
        
        # Check permissions
        is_student = request.user.role == RoleChoices.STUDENT and candidature.etudiant == request.user.etudiant
        is_company = request.user.role == RoleChoices.COMPANY and candidature.offre.entreprise == request.user.entreprise
        
        if not (is_student or is_company) and request.user.role != RoleChoices.ADMIN:
            return HttpResponseForbidden("You don't have access to this document.")
            
        if candidature.state != CandidatureStateChoices.ACCEPTED and candidature.state != CandidatureStateChoices.IN_PROGRESS and candidature.state != CandidatureStateChoices.COMPLETED:
            return HttpResponseForbidden("Convention not available. Candidature not accepted.")

        pdf_bytes = generate_convention_pdf(candidature)
        
        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        filename = f"convention_{candidature.etudiant.username}_{candidature.offre.id}.pdf"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response

class ApplyOfferView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        return self.request.user.role == RoleChoices.STUDENT
        
    def post(self, request, pk):
        offre = get_object_or_404(Offre, pk=pk)
        student = request.user.etudiant
        
        # Check if already applied
        if Candidature.objects.filter(etudiant=student, offre=offre).exists():
            messages.warning(request, "You have already applied for this offer.")
        else:
            Candidature.objects.create(etudiant=student, offre=offre)
            messages.success(request, f"Successfully applied for {offre.title}!")
            
        return redirect('dashboard')

class CreateOfferView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        return self.request.user.role == RoleChoices.COMPANY
        
    def post(self, request):
        title = request.POST.get('title')
        description = request.POST.get('description')
        
        if title and description:
            Offre.objects.create(title=title, description=description, entreprise=request.user.entreprise)
            messages.success(request, "New offer published successfully!")
        else:
            messages.error(request, "Title and description are required.")
            
        return redirect('dashboard')

class UpdateCompetencesView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        return self.request.user.role == RoleChoices.STUDENT
        
    def post(self, request):
        new_competences = request.POST.get('competences')
        if new_competences is not None:
            student = request.user.etudiant
            student.competences = new_competences
            student.save()
            messages.success(request, "Competencies updated. AI Engine recalculated your matches.")
        
        return redirect('dashboard')

class UpdateOfferView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        return self.request.user.role == RoleChoices.COMPANY
        
    def post(self, request, pk):
        offre = get_object_or_404(Offre, pk=pk, entreprise=request.user.entreprise)
        title = request.POST.get('title')
        description = request.POST.get('description')
        if title and description:
            offre.title = title
            offre.description = description
            offre.save()
            messages.success(request, "Offer updated successfully.")
        return redirect('dashboard')

class DeleteOfferView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        return self.request.user.role == RoleChoices.COMPANY
        
    def post(self, request, pk):
        offre = get_object_or_404(Offre, pk=pk, entreprise=request.user.entreprise)
        offre.delete()
        messages.success(request, "Offer removed.")
        return redirect('dashboard')

class DeleteCandidatureView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        return self.request.user.role == RoleChoices.STUDENT
        
    def post(self, request, pk):
        candidature = get_object_or_404(Candidature, pk=pk, etudiant=request.user.etudiant)
        if candidature.state == CandidatureStateChoices.PENDING:
            candidature.delete()
            messages.success(request, "Candidature withdrawn.")
        else:
            messages.error(request, "You can only withdraw pending candidatures.")
        return redirect('dashboard')

class MarkNotificationsReadView(LoginRequiredMixin, View):
    def post(self, request):
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        return redirect('dashboard')

class UploadCVView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        return self.request.user.role == RoleChoices.STUDENT

    def post(self, request):
        cv_file = request.FILES.get('cv_document')
        if cv_file:
            allowed_types = ['application/pdf', 'application/msword',
                             'application/vnd.openxmlformats-officedocument.wordprocessingml.document']
            if cv_file.content_type not in allowed_types:
                messages.error(request, "Only PDF or Word documents are accepted.")
                return redirect('dashboard')
            student = request.user.etudiant
            # delete old CV if exists
            if student.cv_document:
                student.cv_document.delete(save=False)
            student.cv_document = cv_file
            student.save()
            messages.success(request, "CV uploaded successfully! Recruiters can now view it.")
        else:
            messages.error(request, "No file selected.")
        return redirect('dashboard')

class DeleteCVView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        return self.request.user.role == RoleChoices.STUDENT

    def post(self, request):
        student = request.user.etudiant
        if student.cv_document:
            student.cv_document.delete(save=False)
            student.cv_document = None
            student.save()
            messages.success(request, "CV removed from your profile.")
        else:
            messages.warning(request, "No CV on file to delete.")
        return redirect('dashboard')

class AssignEncadrantView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        return self.request.user.role == RoleChoices.STUDENT

    def post(self, request, pk):
        candidature = get_object_or_404(Candidature, pk=pk, etudiant=request.user.etudiant)
        encadrant_username = request.POST.get('encadrant_username', '').strip()

        if not encadrant_username:
            messages.error(request, "Please enter a professor username.")
            return redirect('dashboard')

        try:
            encadrant = Encadrant.objects.get(username=encadrant_username)
            candidature.encadrant = encadrant
            candidature.save()
            # Notify the encadrant
            Notification.objects.create(
                user=encadrant,
                message=f"{request.user.username} has assigned you as their academic supervisor for the internship at '{candidature.offre.entreprise.raison_sociale}'."
            )
            messages.success(request, f"Prof. {encadrant.username} has been assigned as your supervisor!")
        except Encadrant.DoesNotExist:
            messages.error(request, f"No professor account found with username '{encadrant_username}'.")

        return redirect('dashboard')

class CompanyFeedbackView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        return self.request.user.role == RoleChoices.COMPANY

    def post(self, request, pk):
        candidature = get_object_or_404(
            Candidature, pk=pk, offre__entreprise=request.user.entreprise
        )
        if candidature.state not in [
            CandidatureStateChoices.ACCEPTED,
            CandidatureStateChoices.IN_PROGRESS,
            CandidatureStateChoices.COMPLETED
        ]:
            messages.error(request, "Feedback can only be given on active or completed internships.")
            return redirect('dashboard')

        cf = request.POST.get('company_feedback', '').strip()
        if cf:
            candidature.company_feedback = cf
            candidature.save()
            # Notify the encadrant if assigned
            if candidature.encadrant:
                Notification.objects.create(
                    user=candidature.encadrant,
                    message=(
                        f"Enterprise '{request.user.entreprise.raison_sociale}' left a new evaluation "
                        f"for {candidature.etudiant.username}'s internship. Please review it before grading."
                    )
                )
            messages.success(request, "Your evaluation has been submitted to the academic supervisor.")
        else:
            messages.error(request, "Feedback cannot be empty.")

        return redirect('dashboard')

class UploadRapportView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        return self.request.user.role == RoleChoices.STUDENT

    def post(self, request, pk):
        candidature = get_object_or_404(
            Candidature, pk=pk, etudiant=request.user.etudiant
        )
        # Only allow upload when internship is accepted or in progress
        if candidature.state not in [
            CandidatureStateChoices.ACCEPTED,
            CandidatureStateChoices.IN_PROGRESS
        ]:
            messages.error(request, "You can only submit a report for an active internship.")
            return redirect('dashboard')

        rapport = request.FILES.get('rapport_final')
        if not rapport:
            messages.error(request, "No file selected.")
            return redirect('dashboard')

        allowed_types = [
            'application/pdf',
            'application/msword',
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        ]
        if rapport.content_type not in allowed_types:
            messages.error(request, "Only PDF or Word documents are accepted.")
            return redirect('dashboard')

        # Remove old file if exists
        if candidature.rapport_final:
            candidature.rapport_final.delete(save=False)

        candidature.rapport_final = rapport
        candidature.state = CandidatureStateChoices.IN_PROGRESS
        candidature.save()

        # Notify the encadrant
        if candidature.encadrant:
            Notification.objects.create(
                user=candidature.encadrant,
                message=(
                    f"{request.user.username} has submitted their final internship report for "
                    f"'{candidature.offre.title}' at {candidature.offre.entreprise.raison_sociale}. "
                    f"Please download and evaluate it."
                )
            )
        messages.success(request, "Rapport submitted successfully! Your supervisor has been notified.")
        return redirect('dashboard')

class DeleteRapportView(LoginRequiredMixin, UserPassesTestMixin, View):
    def test_func(self):
        return self.request.user.role == RoleChoices.STUDENT

    def post(self, request, pk):
        candidature = get_object_or_404(Candidature, pk=pk, etudiant=request.user.etudiant)
        if candidature.rapport_final:
            candidature.rapport_final.delete(save=False)
            candidature.rapport_final = None
            candidature.save()
            messages.success(request, "Report deleted.")
        else:
            messages.warning(request, "No report on file.")
        return redirect('dashboard')

# ─────────────────────────────────────────────
# 1. Dashboard Administrateur & Validation Comptes
# ─────────────────────────────────────────────

class AdminDashboardView(AdminRequiredMixin, View):
    def get(self, request):
        users = Utilisateur.objects.exclude(is_superuser=True).order_by('-date_joined')
        
        # Stats globales
        total_users = users.count()
        students_count = users.filter(role=RoleChoices.STUDENT).count()
        companies_count = users.filter(role=RoleChoices.COMPANY).count()
        encadrants_count = users.filter(role=RoleChoices.ENCADRANT).count()
        
        total_offers = Offre.objects.count()
        total_candidatures = Candidature.objects.count()
        accepted_candidatures = Candidature.objects.filter(
            state__in=[CandidatureStateChoices.ACCEPTED, CandidatureStateChoices.IN_PROGRESS, CandidatureStateChoices.COMPLETED]
        ).count()
        
        acceptance_rate = round((accepted_candidatures / total_candidatures * 100), 1) if total_candidatures > 0 else 0
        
        notifications = request.user.notifications.all()
        unread_count = notifications.filter(is_read=False).count()
        
        context = {
            'role': request.user.role,
            'users': users,
            'notifications': notifications,
            'unread_count': unread_count,
            'stats': {
                'total_users': total_users,
                'students_count': students_count,
                'companies_count': companies_count,
                'encadrants_count': encadrants_count,
                'total_offers': total_offers,
                'total_candidatures': total_candidatures,
                'acceptance_rate': acceptance_rate
            }
        }
        return render(request, 'core/admin_dashboard.html', context)

class ToggleUserStatusView(AdminRequiredMixin, View):
    def post(self, request, pk):
        user = get_object_or_404(Utilisateur, pk=pk)
        if user.is_superuser:
            messages.error(request, "Impossible de modifier un super-administrateur.")
        else:
            user.is_approved = not user.is_approved
            user.save()
            status = "activé" if user.is_approved else "désactivé"
            messages.success(request, f"Le compte de {user.username} a été {status}.")
        return redirect('admin_dashboard')

class DeleteUserView(AdminRequiredMixin, View):
    def post(self, request, pk):
        user = get_object_or_404(Utilisateur, pk=pk)
        if user.is_superuser:
            messages.error(request, "Impossible de supprimer un super-administrateur.")
        else:
            username = user.username
            user.delete()
            messages.success(request, f"L'utilisateur {username} a été supprimé.")
        return redirect('admin_dashboard')


# ─────────────────────────────────────────────
# 2. Recherche et Filtrage des Offres
# ─────────────────────────────────────────────

class SearchOffersView(LoginRequiredMixin, View):
    def get(self, request):
        query = request.GET.get('q', '')
        company_id = request.GET.get('company', '')
        
        offres = Offre.objects.all().order_by('-date_publication')
        
        if query:
            offres = offres.filter(
                Q(title__icontains=query) | Q(description__icontains=query)
            )
        
        if company_id:
            offres = offres.filter(entreprise_id=company_id)
            
        # Si on est étudiant, on garde le matching mais on l'applique sur la liste filtrée
        ranked_offers = []
        if request.user.role == RoleChoices.STUDENT:
            ranked_offers = rank_offers_for_student(request.user.etudiant, offres)
        else:
            # Pour les autres, un faux score ou pas de score
            ranked_offers = [(offre, 0) for offre in offres]
            
        companies = Entreprise.objects.all()
        
        context = {
            'role': request.user.role,
            'ranked_offers': ranked_offers,
            'companies': companies,
            'query': query,
            'selected_company': company_id
        }
        return render(request, 'core/search_offers.html', context)


# ─────────────────────────────────────────────
# 3. Statistiques Avancées (API pour Chart.js)
# ─────────────────────────────────────────────

class AdvancedStatsAPIView(LoginRequiredMixin, View):
    def get(self, request):
        # 1. Évolution des candidatures (les 7 derniers jours)
        today = timezone.now().date()
        days = [(today - timedelta(days=i)) for i in range(6, -1, -1)]
        
        evolution_labels = [d.strftime("%Y-%m-%d") for d in days]
        evolution_data = []
        
        for d in days:
            count = Candidature.objects.filter(date_candidature__date=d).count()
            evolution_data.append(count)
            
        # 2. Activité par entreprise (Top 5)
        top_companies = Candidature.objects.values('offre__entreprise__raison_sociale') \
            .annotate(total=Count('id')).order_by('-total')[:5]
            
        company_labels = [item['offre__entreprise__raison_sociale'] for item in top_companies]
        company_data = [item['total'] for item in top_companies]
        
        # 3. Répartition des statuts
        status_counts = Candidature.objects.values('state').annotate(total=Count('id'))
        status_labels = []
        status_data = []
        for item in status_counts:
            status_labels.append(item['state'])
            status_data.append(item['total'])
            
        return JsonResponse({
            'evolution': {
                'labels': evolution_labels,
                'data': evolution_data
            },
            'companies': {
                'labels': company_labels,
                'data': company_data
            },
            'status': {
                'labels': status_labels,
                'data': status_data
            }
        })


# ─────────────────────────────────────────────
# 4. Validation des Conventions par l'Encadrant
# ─────────────────────────────────────────────

class ValidateConventionView(EncadrantRequiredMixin, View):
    def post(self, request, pk):
        candidature = get_object_or_404(Candidature, pk=pk, encadrant=request.user.encadrant)
        
        action = request.POST.get('action')
        comment = request.POST.get('comment', '')
        
        if action == 'validate':
            candidature.convention_status = ConventionStatusChoices.VALIDATED
            messages.success(request, f"La convention pour {candidature.etudiant.username} a été VALIDÉE.")
        elif action == 'reject':
            candidature.convention_status = ConventionStatusChoices.REJECTED
            messages.warning(request, f"La convention pour {candidature.etudiant.username} a été REFUSÉE.")
            
        candidature.convention_comment = comment
        candidature.save()
        
        # Notification à l'étudiant et l'entreprise
        Notification.objects.create(
            user=candidature.etudiant,
            message=f"Le statut de votre convention a été mis à jour: {candidature.get_convention_status_display()}"
        )
        Notification.objects.create(
            user=candidature.offre.entreprise,
            message=f"La convention de {candidature.etudiant.username} a été: {candidature.get_convention_status_display()}"
        )
        
        return redirect('dashboard')
