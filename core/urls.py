from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/patient/', views.dashboard_patient, name='dashboard_patient'),
    path('dashboard/medecin/', views.dashboard_medecin, name='dashboard_medecin'),
    path('patient/rendez-vous/', views.prendre_rendez_vous, name='prendre_rendez_vous'),
    path('patient/mes-rendez-vous/', views.mes_rendez_vous, name='mes_rendez_vous'),
    path('medecin/rendez-vous/', views.mes_rendez_vous_medecin, name='mes_rendez_vous_medecin'),
    path('medecin/confirmer-rendez-vous/<int:rdv_id>/', views.confirmer_rendez_vous, name='confirmer_rendez_vous'),
    path('medecin/annuler-rendez-vous/<int:rdv_id>/', views.annuler_rendez_vous_medecin, name='annuler_rendez_vous_medecin'),
    path('medecin/consultation/<int:rdv_id>/', views.consultation_en_ligne, name='consultation_en_ligne'),
    path('medecin/enregistrer-consultation/<int:rdv_id>/', views.enregistrer_consultation, name='enregistrer_consultation'),
    path('consultation/<int:consultation_id>/', views.voir_consultation, name='voir_consultation'),
    path('patient/annuler-rendez-vous/<int:rdv_id>/', views.annuler_rendez_vous, name='annuler_rendez_vous'),
    path('patient/historique-consultations/', views.historique_consultations, name='historique_consultations'),
    path('patient/ordonnance/<int:consultation_id>/pdf/',views.generate_ordonnance_pdf, name='generate_ordonnance_pdf'),
    path('patient/profil/',views.profil_patient, name='profil_patient'),
    path('medecin/profil/',views.profil_medecin, name='profil_medecin'),
    path('medecin/patients/', views.historique_patients_medecin, name='historique_patients_medecin'),
    path('medecin/patients/<int:patient_id>/', views.details_patient, name='details_patient'),
    path('medecin/creer-consultation/', views.creer_consultation, name='creer_consultation'),
    path('profil/pdf/', views.generate_profil_pdf, name='generate_profil_pdf'),
    path('messagerie/<int:destinataire_id>/', views.conversation_view, name='conversation'),
    path('messagerie/', views.boite_de_reception, name='boite_de_reception'),
    path('profil/update/', views.update_profile, name='update_profile'),
    path('profil/update-photo/', views.update_profile_photo, name='update_profile_photo'),


]

