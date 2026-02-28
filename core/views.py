from datetime import date
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from .forms import RegisterForm
from .models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import authenticate, login
from .forms import RendezVousForm
from django.shortcuts import get_object_or_404
from .models import RendezVous
from .models import Consultation
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
import uuid
from django.db.models import Q
from .forms import MessageForm
from .models import Message, MaladieChronique, ConseilSante
import json
from django.http import JsonResponse
def home_view(request):
    # Vue pour la page d'accueil
    return render(request, 'core/home.html')

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('core/login.html')  # à modifier selon ta logique
    else:
        form = RegisterForm()
    return render(request, 'core/register.html', {'form': form})


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            # 🔁 Redirige vers le bon dashboard
            if user.role == "medecin":
                return redirect("dashboard_medecin")
            elif user.role == "patient":
                return redirect("dashboard_patient")
        else:
            messages.error(request, "Nom d'utilisateur ou mot de passe incorrect.")

    return render(request, "core/login.html")

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def dashboard_medecin(request):
    # Si l'utilisateur est un patient, le rediriger vers le tableau de bord patient
    if request.user.role == "patient":
        return redirect("dashboard_patient")
    
    # Récupérer les rendez-vous du médecin
    rendez_vous = RendezVous.objects.filter(medecin=request.user).order_by('date', 'heure')
    
    # Récupérer les consultations du médecin
    consultations = Consultation.objects.filter(medecin=request.user).order_by('-date_consultation')
    
    # Récupérer le nombre de rendez-vous à venir aujourd'hui
    from datetime import date
    rendez_vous_aujourdhui = rendez_vous.filter(date=date.today(), statut='confirmé').count()
    
    return render(request, "core/dashboard_medecin.html", {
        'rendez_vous': rendez_vous,
        'consultations': consultations,
        'rendez_vous_a_venir': rendez_vous_aujourdhui
    })

@login_required
def dashboard_patient(request):
    # Si l'utilisateur est un médecin, le rediriger vers le tableau de bord médecin
    if request.user.role == "medecin":
        return redirect("dashboard_medecin")
    
    # Récupérer toutes les maladies chroniques pour le filtre
    maladies = MaladieChronique.objects.all().order_by('nom')
    
    # Récupérer les filtres depuis les paramètres GET
    maladie_id = request.GET.get('maladie')
    categorie = request.GET.get('categorie')
    recherche = request.GET.get('q')
    
    # Récupérer tous les conseils de santé
    conseils = ConseilSante.objects.all().order_by('-date_creation')
    
    # Appliquer les filtres si nécessaire
    if maladie_id:
        conseils = conseils.filter(maladie_id=maladie_id)
    
    if categorie:
        conseils = conseils.filter(categorie=categorie)
    
    if recherche:
        conseils = conseils.filter(Q(titre__icontains=recherche) | Q(contenu__icontains=recherche))
    
    # Liste des catégories pour le filtre
    categories = ConseilSante.CATEGORIE_CHOICES
    
    return render(request, "core/dashboard_patient.html", {
        'conseils': conseils,
        'maladies': maladies,
        'categories': categories,
        'maladie_selectionnee': maladie_id,
        'categorie_selectionnee': categorie,
        'recherche': recherche
    })

@login_required
def prendre_rendez_vous(request):
    if request.method == 'POST':
        form = RendezVousForm(request.POST)
        if form.is_valid():
            rdv = form.save(commit=False)
            rdv.patient = request.user
            rdv.save()
            return redirect('mes_rendez_vous')
    else:
        form = RendezVousForm()
    return render(request, 'core/prendre_rendez_vous.html', {'form': form})

@login_required
def mes_rendez_vous(request):
    # Si l'utilisateur est un médecin, le rediriger vers la vue des rendez-vous médecin
    if request.user.role == "medecin":
        return redirect("mes_rendez_vous_medecin")
        
    from datetime import datetime
    now = datetime.now()
    
    # Récupérer tous les rendez-vous du patient
    mes_rdv = RendezVous.objects.filter(patient=request.user).order_by('date', 'heure')
    
    # Séparer les rendez-vous à venir et passés
    rendez_vous_a_venir = []
    rendez_vous_passes = []
    
    for rdv in mes_rdv:
        # Combiner date et heure pour la comparaison
        rdv_datetime = datetime.combine(rdv.date.date(), rdv.heure)
        if rdv_datetime > now and rdv.statut != 'annulé':
            rendez_vous_a_venir.append(rdv)
        else:
            rendez_vous_passes.append(rdv)
    
    # Trouver le prochain rendez-vous (celui qui est le plus proche dans le temps)
    prochain_rdv = None
    if rendez_vous_a_venir:
        prochain_rdv = rendez_vous_a_venir[0]
    
    return render(request, 'core/mes_rendez_vous.html', {
        'rendez_vous_a_venir': rendez_vous_a_venir,
        'rendez_vous_passes': rendez_vous_passes,
        'prochain_rdv': prochain_rdv
    })

@login_required
def annuler_rendez_vous(request, rdv_id):
    rdv = get_object_or_404(RendezVous, id=rdv_id, patient=request.user)
    
    if rdv.statut == 'à venir':
        rdv.statut = 'annulé'
        rdv.save()
        messages.success(request, "Rendez-vous annulé avec succès.")
    else:
        messages.warning(request, "Ce rendez-vous ne peut pas être annulé.")

    return redirect('mes_rendez_vous')

@login_required
def historique_consultations(request):
    consultations = Consultation.objects.filter(patient=request.user).order_by('-date_consultation')
    return render(request, 'core/historique_consultations.html', {'consultations': consultations})

@login_required
def creer_consultation(request):
    # Vérifier que l'utilisateur est un médecin
    if request.user.role != "medecin":
        messages.error(request, "Seuls les médecins peuvent créer des consultations.")
        return redirect('dashboard_patient')
    
    # Récupérer l'ID du patient s'il est fourni
    patient_id = request.GET.get('patient')
    patient = None
    
    if patient_id:
        patient = get_object_or_404(User, id=patient_id, role='patient')
    
    # Récupérer l'ID du rendez-vous s'il est fourni
    rdv_id = request.GET.get('rdv')
    rendez_vous = None
    
    if rdv_id:
        rendez_vous = get_object_or_404(RendezVous, id=rdv_id)
        # Vérifier que le médecin est bien celui associé au rendez-vous
        if rendez_vous.medecin != request.user:
            messages.error(request, "Vous n'avez pas accès à ce rendez-vous.")
            return redirect('mes_rendez_vous_medecin')
        
        # Rediriger vers la page de consultation en ligne si un rendez-vous est spécifié
        return redirect('consultation_en_ligne', rdv_id=rendez_vous.id)
    
    # Si nous avons un patient mais pas de rendez-vous, créer un nouveau rendez-vous
    if patient and not rendez_vous:
        # Créer un rendez-vous immédiat
        from datetime import date, datetime
        today = date.today()
        now = datetime.now().time()
        
        nouveau_rdv = RendezVous.objects.create(
            patient=patient,
            medecin=request.user,
            date=today,
            heure=now,
            motif="Consultation immédiate",
            statut="confirmé"
        )
        
        # Rediriger vers la page de consultation
        return redirect('consultation_en_ligne', rdv_id=nouveau_rdv.id)
    
    # Sinon, afficher le formulaire de création de consultation
    return render(request, 'core/creer_consultation.html', {
        'patient': patient
    })

@login_required
def consultation_en_ligne(request, rdv_id):
    # Vérifier que l'utilisateur est un médecin
    if request.user.role != "medecin":
        messages.error(request, "Seuls les médecins peuvent accéder à cette page.")
        return redirect('dashboard_patient')
    
    # Récupérer le rendez-vous
    rendez_vous = get_object_or_404(RendezVous, id=rdv_id)
    
    # Vérifier que le médecin est bien celui associé au rendez-vous
    if rendez_vous.medecin != request.user:
        messages.error(request, "Vous n'avez pas accès à ce rendez-vous.")
        return redirect('mes_rendez_vous_medecin')
    
    # Récupérer les consultations précédentes du patient
    consultations_precedentes = Consultation.objects.filter(
        patient=rendez_vous.patient
    ).order_by('-date_consultation')
    
    # Simuler un dossier médical (vous devrez créer ce modèle)
    dossier_medical = {
        'antecedents': 'Aucun antécédent médical connu.',
        'allergies': 'Aucune allergie connue.',
        'traitements_en_cours': 'Aucun traitement en cours.'
    }
    
    return render(request, 'core/consultation_en_ligne.html', {
        'rendez_vous': rendez_vous,
        'consultations_precedentes': consultations_precedentes,
        'dossier_medical': dossier_medical
    })

@login_required
def profil_patient(request):
    user = request.user
    if user.role != "patient":
        return HttpResponse("Accès interdit", status=403)
    
    # Récupérer les consultations du patient
    consultations = Consultation.objects.filter(patient=user).order_by('-date_consultation')
    consultations_count = consultations.count()
    derniere_consultation = consultations.first()
    
    # Récupérer les rendez-vous du patient
    from datetime import date
    today = date.today()
    rendez_vous = RendezVous.objects.filter(patient=user).order_by('date', 'heure')
    rendez_vous_count = rendez_vous.count()
    
    # Récupérer le prochain rendez-vous
    prochain_rdv = rendez_vous.filter(date__gte=today, statut='confirmé').first()
    
    context = {
        'user': user,
        'consultations': consultations,
        'consultations_count': consultations_count,
        'derniere_consultation': derniere_consultation,
        'rendez_vous_count': rendez_vous_count,
        'prochain_rdv': prochain_rdv
    }
    
    return render(request, 'core/profil_patient.html', context)

@login_required
def profil_medecin(request):
    user = request.user
    if user.role != "medecin":
        return HttpResponse("Accès interdit", status=403)
    
    # Récupérer les statistiques du médecin
    total_patients = RendezVous.objects.filter(medecin=user).values('patient').distinct().count()
    total_consultations = Consultation.objects.filter(medecin=user).count()
    rendez_vous_a_venir = RendezVous.objects.filter(medecin=user, statut='confirmé').count()
    
    return render(request, 'core/profil_medecin.html', {
        'user': user,
        'total_patients': total_patients,
        'total_consultations': total_consultations,
        'rendez_vous_a_venir': rendez_vous_a_venir
    })

@login_required
def generate_profil_pdf(request):
    user = request.user

    template_path = 'core/profil_pdf.html'
    context = {'user': user}
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="profil.pdf"'

    template = get_template(template_path)
    html = template.render(context)

    pisa_status = pisa.CreatePDF(html, dest=response)
    
    if pisa_status.err:
        return HttpResponse('Erreur lors de la génération du PDF', status=500)
    
    return response

@login_required
def conversation_view(request, destinataire_id):
    from .models import User
    destinataire = get_object_or_404(User, id=destinataire_id)
    
    # Récupérer les messages de la conversation actuelle
    messages_qs = Message.objects.filter(
        Q(expediteur=request.user, destinataire=destinataire) |
        Q(expediteur=destinataire, destinataire=request.user)
    ).order_by('date_envoi')

    # Marquer les messages comme lus
    for msg in messages_qs.filter(destinataire=request.user, lu=False):
        msg.lu = True
        msg.save()

    # Traitement du formulaire d'envoi de message
    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            nouveau_msg = form.save(commit=False)
            nouveau_msg.expediteur = request.user
            nouveau_msg.destinataire = destinataire
            nouveau_msg.save()
            return redirect('conversation', destinataire_id=destinataire.id)
    else:
        form = MessageForm()

    # Récupérer la liste des conversations pour la sidebar (même code que dans boite_de_reception)
    user = request.user
    all_messages = Message.objects.filter(Q(expediteur=user) | Q(destinataire=user))
    
    expediteur_ids = all_messages.values_list('expediteur', flat=True).distinct()
    destinataire_ids = all_messages.values_list('destinataire', flat=True).distinct()
    
    contacts_ids = expediteur_ids.union(destinataire_ids)
    contacts_ids = [cid for cid in contacts_ids if cid != user.id]
    
    conversations = []
    for contact_id in contacts_ids:
        contact = User.objects.get(id=contact_id)
        
        last_message = Message.objects.filter(
            Q(expediteur=user, destinataire=contact) |
            Q(expediteur=contact, destinataire=user)
        ).order_by('-date_envoi').first()
        
        unread_count = Message.objects.filter(
            expediteur=contact,
            destinataire=user,
            lu=False
        ).count()
        
        conversations.append({
            'contact': contact,
            'last_message': last_message,
            'unread_count': unread_count
        })

    return render(request, 'core/conversation.html', {
        'form': form,
        'destinataire': destinataire,
        'messages': messages_qs,
        'conversations': conversations
    })

@login_required
@login_required
def generate_ordonnance_pdf(request, consultation_id):
    # Récupérer la consultation
    consultation = get_object_or_404(Consultation, id=consultation_id)
    
    # Vérifier que l'utilisateur est soit le patient, soit le médecin de la consultation
    if request.user != consultation.patient and request.user != consultation.medecin:
        return HttpResponse("Accès interdit", status=403)
    
    # Convertir l'ordonnance JSON en liste d'objets Python
    ordonnance = []
    if consultation.ordonnance:
        try:
            ordonnance = json.loads(consultation.ordonnance)
        except json.JSONDecodeError:
            ordonnance = []
    
    template_path = 'core/ordonnance_pdf.html'
    context = {
        'consultation': consultation,
        'ordonnance': ordonnance,
        'date': consultation.date_consultation.strftime('%d/%m/%Y'),
    }
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="ordonnance_{consultation_id}.pdf"'
    
    template = get_template(template_path)
    html = template.render(context)
    
    pisa_status = pisa.CreatePDF(html, dest=response)
    
    if pisa_status.err:
        return HttpResponse('Erreur lors de la génération du PDF', status=500)
    
    return response

@login_required
def mes_rendez_vous_medecin(request):
    # Vérifier que l'utilisateur est un médecin
    if request.user.role != "medecin":
        messages.error(request, "Seuls les médecins peuvent accéder à cette page.")
        return redirect('dashboard_patient')
    
    # Récupérer les filtres depuis les paramètres GET
    date_filtre = request.GET.get('date')
    statut_filtre = request.GET.get('statut')
    patient_filtre = request.GET.get('patient')
    
    # Récupérer tous les rendez-vous du médecin
    rendez_vous = RendezVous.objects.filter(medecin=request.user)
    
    # Appliquer les filtres si nécessaire
    if date_filtre:
        rendez_vous = rendez_vous.filter(date=date_filtre)
    
    if statut_filtre:
        rendez_vous = rendez_vous.filter(statut=statut_filtre)
    
    if patient_filtre:
        rendez_vous = rendez_vous.filter(
            Q(patient__first_name__icontains=patient_filtre) | 
            Q(patient__last_name__icontains=patient_filtre)
        )
    
    # Séparer les rendez-vous à venir et passés
    from datetime import date as date_obj
    today = date_obj.today()
    
    rendez_vous_a_venir = rendez_vous.filter(
        Q(date__gt=today) | 
        Q(date=today, statut='confirmé')
    ).order_by('date', 'heure')
    
    rendez_vous_passes = rendez_vous.filter(
        Q(date__lt=today) | 
        Q(date=today, statut='annulé')
    ).order_by('-date', '-heure')
    
    return render(request, 'core/mes_rendez_vous_medecin.html', {
        'rendez_vous_a_venir': rendez_vous_a_venir,
        'rendez_vous_passes': rendez_vous_passes,
        'date_filtre': date_filtre,
        'statut_filtre': statut_filtre,
        'patient_filtre': patient_filtre
    })

@login_required
def confirmer_rendez_vous(request, rdv_id):
    # Vérifier que l'utilisateur est un médecin
    if request.user.role != "medecin":
        messages.error(request, "Seuls les médecins peuvent confirmer des rendez-vous.")
        return redirect('dashboard_patient')
    
    # Récupérer le rendez-vous
    rendez_vous = get_object_or_404(RendezVous, id=rdv_id)
    
    # Vérifier que le médecin est bien celui associé au rendez-vous
    if rendez_vous.medecin != request.user:
        messages.error(request, "Vous n'avez pas accès à ce rendez-vous.")
        return redirect('mes_rendez_vous_medecin')
    
    # Confirmer le rendez-vous
    rendez_vous.statut = 'confirmé'
    rendez_vous.save()
    
    messages.success(request, f"Le rendez-vous avec {rendez_vous.patient.first_name} {rendez_vous.patient.last_name} a été confirmé.")
    return redirect('mes_rendez_vous_medecin')

@login_required
def annuler_rendez_vous_medecin(request, rdv_id):
    # Vérifier que l'utilisateur est un médecin
    if request.user.role != "medecin":
        messages.error(request, "Seuls les médecins peuvent annuler des rendez-vous.")
        return redirect('dashboard_patient')
    
    # Récupérer le rendez-vous
    rendez_vous = get_object_or_404(RendezVous, id=rdv_id)
    
    # Vérifier que le médecin est bien celui associé au rendez-vous
    if rendez_vous.medecin != request.user:
        messages.error(request, "Vous n'avez pas accès à ce rendez-vous.")
        return redirect('mes_rendez_vous_medecin')
    
    # Annuler le rendez-vous
    rendez_vous.statut = 'annulé'
    rendez_vous.save()
    
    messages.success(request, f"Le rendez-vous avec {rendez_vous.patient.first_name} {rendez_vous.patient.last_name} a été annulé.")
    return redirect('mes_rendez_vous_medecin')

@login_required
def enregistrer_consultation(request, rdv_id):
    # Vérifier que l'utilisateur est un médecin
    if request.user.role != "medecin":
        messages.error(request, "Seuls les médecins peuvent enregistrer des consultations.")
        return redirect('dashboard_patient')
    
    # Récupérer le rendez-vous
    rendez_vous = get_object_or_404(RendezVous, id=rdv_id)
    
    # Vérifier que le médecin est bien celui associé au rendez-vous
    if rendez_vous.medecin != request.user:
        messages.error(request, "Vous n'avez pas accès à ce rendez-vous.")
        return redirect('mes_rendez_vous_medecin')
    
    if request.method == 'POST':
        # Créer une nouvelle consultation
        consultation = Consultation(
            patient=rendez_vous.patient,
            medecin=request.user,
            date_consultation=rendez_vous.date,
            motif=request.POST.get('motif', ''),
            symptomes=request.POST.get('symptomes', ''),
            diagnostic=request.POST.get('diagnostic', ''),
            conclusion=request.POST.get('conclusion', ''),
            rendez_vous=rendez_vous
        )
        consultation.save()
        
        # Traiter les médicaments de l'ordonnance
        medicaments = request.POST.getlist('medicament[]')
        dosages = request.POST.getlist('dosage[]')
        posologies = request.POST.getlist('posologie[]')
        
        # Créer l'ordonnance sous forme de JSON
        ordonnance_data = []
        for i in range(len(medicaments)):
            if medicaments[i].strip():  # Vérifier que le médicament n'est pas vide
                ordonnance_data.append({
                    'medicament': medicaments[i],
                    'dosage': dosages[i] if i < len(dosages) else '',
                    'posologie': posologies[i] if i < len(posologies) else ''
                })
        
        # Enregistrer l'ordonnance dans la consultation
        consultation.ordonnance = json.dumps(ordonnance_data)
        consultation.instructions = request.POST.get('instructions', '')
        consultation.save()
        
        messages.success(request, "La consultation a été enregistrée et l'ordonnance a été envoyée au patient.")
        return redirect('mes_rendez_vous_medecin')
    
    # Si la méthode n'est pas POST, rediriger vers la page de consultation
    return redirect('consultation_en_ligne', id=rdv_id)

@login_required
def voir_consultation(request, consultation_id):
    # Récupérer la consultation
    consultation = get_object_or_404(Consultation, id=consultation_id)
    
    # Vérifier que l'utilisateur est soit le patient, soit le médecin de la consultation
    if request.user != consultation.patient and request.user != consultation.medecin:
        messages.error(request, "Vous n'avez pas accès à cette consultation.")
        return redirect('dashboard_patient' if request.user.role == 'patient' else 'dashboard_medecin')
    
    # Convertir l'ordonnance JSON en liste d'objets Python
    ordonnance = []
    if consultation.ordonnance:
        try:
            ordonnance = json.loads(consultation.ordonnance)
        except json.JSONDecodeError:
            ordonnance = []
    
    return render(request, 'core/voir_consultation.html', {
        'consultation': consultation,
        'ordonnance': ordonnance
    })

@login_required
def historique_patients_medecin(request):
    # Vérifier que l'utilisateur est un médecin
    if request.user.role != "medecin":
        messages.error(request, "Seuls les médecins peuvent accéder à cette page.")
        return redirect('dashboard_patient')
    
    # Récupérer les filtres depuis les paramètres GET
    query = request.GET.get('q', '')
    date_debut = request.GET.get('date_debut')
    date_fin = request.GET.get('date_fin')
    
    # Récupérer tous les patients du médecin (ceux qui ont eu au moins une consultation avec lui)
    patients_ids = Consultation.objects.filter(medecin=request.user).values_list('patient', flat=True).distinct()
    patients = User.objects.filter(id__in=patients_ids)
    
    # Appliquer les filtres si nécessaire
    if query:
        patients = patients.filter(
            Q(first_name__icontains=query) | 
            Q(last_name__icontains=query) | 
            Q(email__icontains=query)
        )
    
    # Enrichir les données des patients avec des informations supplémentaires
    for patient in patients:
        # Nombre de consultations
        patient.nb_consultations = Consultation.objects.filter(medecin=request.user, patient=patient).count()
        
        # Dernière consultation
        patient.derniere_consultation = Consultation.objects.filter(
            medecin=request.user, 
            patient=patient
        ).order_by('-date_consultation').first()
    
    return render(request, 'core/historique_patients_medecin.html', {
        'patients': patients,
        'query': query,
        'date_debut': date_debut,
        'date_fin': date_fin
    })

@login_required
def details_patient(request, patient_id):
    # Vérifier que l'utilisateur est un médecin
    if request.user.role != "medecin":
        messages.error(request, "Seuls les médecins peuvent accéder à cette page.")
        return redirect('dashboard_patient')
    
    # Récupérer le patient
    patient = get_object_or_404(User, id=patient_id, role='patient')
    
    # Récupérer les consultations du patient avec ce médecin
    consultations = Consultation.objects.filter(
        medecin=request.user,
        patient=patient
    ).order_by('-date_consultation')
    
    # Récupérer les rendez-vous du patient avec ce médecin
    rendez_vous = RendezVous.objects.filter(
        medecin=request.user,
        patient=patient
    ).order_by('-date')
    
    # Date d'aujourd'hui pour comparer avec les rendez-vous
    from datetime import date
    today = date.today()
    
    return render(request, 'core/details_patient.html', {
        'patient': patient,
        'consultations': consultations,
        'rendez_vous': rendez_vous,
        'today': today
    })

@login_required
def boite_de_reception(request):
    user = request.user

    # Récupérer les messages pour les conversations existantes
    messages = Message.objects.filter(Q(expediteur=user) | Q(destinataire=user))

    expediteur_ids = messages.values_list('expediteur', flat=True).distinct()
    destinataire_ids = messages.values_list('destinataire', flat=True).distinct()

    contacts_ids = expediteur_ids.union(destinataire_ids)

    # Filtrer en python pour retirer l'utilisateur courant
    contacts_ids = [cid for cid in contacts_ids if cid != user.id]

    from .models import User
    conversations = []
    for contact_id in contacts_ids:
        contact = User.objects.get(id=contact_id)
        
        last_message = Message.objects.filter(
            Q(expediteur=user, destinataire=contact) |
            Q(expediteur=contact, destinataire=user)
        ).order_by('-date_envoi').first()

        unread_count = Message.objects.filter(
            expediteur=contact,
            destinataire=user,
            lu=False
        ).count()

        conversations.append({
            'contact': contact,
            'last_message': last_message,
            'unread_count': unread_count
        })
    
    # Récupérer tous les utilisateurs pour afficher dans la liste principale
    # Exclure l'utilisateur courant
    all_users = User.objects.exclude(id=user.id).order_by('role', 'first_name')
    
    # Séparer les médecins et les patients
    doctors = all_users.filter(role='medecin')
    patients = all_users.filter(role='patient')

    return render(request, 'core/boite_de_reception.html', {
        'conversations': conversations,
        'doctors': doctors,
        'patients': patients,
        'all_users': all_users
    })

@login_required
def update_profile(request):
    if request.method == 'POST':
        user = request.user
        try:
            # Mettre à jour les informations du profil
            user.first_name = request.POST.get('first_name', user.first_name)
            user.last_name = request.POST.get('last_name', user.last_name)
            user.email = request.POST.get('email', user.email)
            user.phone = request.POST.get('phone', user.phone)
            user.address = request.POST.get('address', user.address)
            user.save()
            
            # Enregistrer l'action dans l'historique
            Historique.objects.create(
                user=user,
                action="Mise à jour du profil"
            )
            
            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False, 'error': 'Méthode non autorisée'})

@login_required
def update_profile_photo(request):
    if request.method == 'POST' and request.FILES.get('photo'):
        user = request.user
        try:
            # Supprimer l'ancienne photo si elle existe
            if user.photo:
                # Supprimer le fichier physique
                import os
                if os.path.isfile(user.photo.path):
                    os.remove(user.photo.path)
            
            # Enregistrer la nouvelle photo
            user.photo = request.FILES['photo']
            user.save()
            
            # Enregistrer l'action dans l'historique
            Historique.objects.create(
                user=user,
                action="Mise à jour de la photo de profil"
            )
            
            # Rediriger vers la page de profil appropriée
            if user.role == 'medecin':
                return redirect('profil_medecin')
            else:
                return redirect('profil_patient')
        except Exception as e:
            messages.error(request, f"Erreur lors de la mise à jour de la photo: {str(e)}")
    
    messages.error(request, "Aucune photo fournie ou méthode non autorisée")
    return redirect('profil_patient' if request.user.role == 'patient' else 'profil_medecin')
