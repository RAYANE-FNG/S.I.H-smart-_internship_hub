from django.urls import path
from django.views.generic import TemplateView
from core.views import (
    DashboardDispatcher, 
    ExamineApplicationView, 
    GradeInternshipView, 
    DownloadConventionView,
    ApplyOfferView,
    CreateOfferView,
    UpdateCompetencesView,
    SignUpView,
    EmailLoginView,
    UpdateOfferView,
    DeleteOfferView,
    DeleteCandidatureView,
    MarkNotificationsReadView,
    UploadCVView,
    DeleteCVView,
    AssignEncadrantView,
    CompanyFeedbackView,
    UploadRapportView,
    DeleteRapportView,
    AdminDashboardView,
    ToggleUserStatusView,
    DeleteUserView,
    SearchOffersView,
    AdvancedStatsAPIView,
    ValidateConventionView
)

urlpatterns = [
    path('', TemplateView.as_view(template_name='core/index.html'), name='home'),
    path('signup/', SignUpView.as_view(), name='signup'),
    path('accounts/login/', EmailLoginView.as_view(), name='login'),
    path('dashboard/', DashboardDispatcher.as_view(), name='dashboard'),
    path('candidature/<int:pk>/examine/<str:action>/', ExamineApplicationView.as_view(), name='examine_application'),
    path('candidature/<int:pk>/grade/', GradeInternshipView.as_view(), name='grade_internship'),
    path('candidature/<int:pk>/convention/', DownloadConventionView.as_view(), name='download_convention'),
    
    path('offer/apply/<int:pk>/', ApplyOfferView.as_view(), name='apply_offer'),
    path('offer/create/', CreateOfferView.as_view(), name='create_offer'),
    path('offer/update/<int:pk>/', UpdateOfferView.as_view(), name='update_offer'),
    path('offer/delete/<int:pk>/', DeleteOfferView.as_view(), name='delete_offer'),
    path('candidature/delete/<int:pk>/', DeleteCandidatureView.as_view(), name='delete_candidature'),
    path('profile/update/', UpdateCompetencesView.as_view(), name='update_competences'),
    path('notifications/read/', MarkNotificationsReadView.as_view(), name='mark_notifications_read'),
    path('profile/cv/upload/', UploadCVView.as_view(), name='upload_cv'),
    path('profile/cv/delete/', DeleteCVView.as_view(), name='delete_cv'),
    path('candidature/<int:pk>/assign-encadrant/', AssignEncadrantView.as_view(), name='assign_encadrant'),
    path('candidature/<int:pk>/company-feedback/', CompanyFeedbackView.as_view(), name='company_feedback'),
    path('candidature/<int:pk>/upload-rapport/', UploadRapportView.as_view(), name='upload_rapport'),
    path('candidature/<int:pk>/delete-rapport/', DeleteRapportView.as_view(), name='delete_rapport'),
    
    # Admin
    path('admin-dashboard/', AdminDashboardView.as_view(), name='admin_dashboard'),
    path('admin-dashboard/users/<int:pk>/toggle/', ToggleUserStatusView.as_view(), name='toggle_user_status'),
    path('admin-dashboard/users/<int:pk>/delete/', DeleteUserView.as_view(), name='delete_user'),
    
    # Search
    path('offers/search/', SearchOffersView.as_view(), name='search_offers'),
    
    # Stats API
    path('api/stats/', AdvancedStatsAPIView.as_view(), name='api_advanced_stats'),
    
    # Validation Convention
    path('candidature/<int:pk>/validate-convention/', ValidateConventionView.as_view(), name='validate_convention'),
]
