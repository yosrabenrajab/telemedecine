from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.utils import timezone
class User(AbstractUser):
    ROLE_CHOICES = (
        ('medecin', 'Médecin'),
        ('patient', 'Patient'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    phone = models.CharField(max_length=20, blank=True)
    address = models.CharField(max_length=255, blank=True)
    photo = models.ImageField(upload_to='profile_photos/', null=True, blank=True)

    def __str__(self):
        return f"{self.username} ({self.role})"
        
    def get_photo_url(self):
        if self.photo and hasattr(self.photo, 'url'):
            return self.photo.url
        return '/static/images/default_profile.png'

class RendezVous(models.Model):
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='rendezvous_patient')
    medecin = models.ForeignKey(User, on_delete=models.CASCADE, related_name='rendezvous_medecin')
    date = models.DateTimeField()
    heure = models.TimeField()
    statut = models.CharField(max_length=20, choices=[
        ('en_attente', 'En attente'),
        ('confirmé', 'Confirmé'),
        ('annulé', 'Annulé'),
        ('terminé', 'Terminé')
    ], default='en_attente')

    def __str__(self):
        return f"{self.patient.username} - {self.medecin.username} le {self.date} à {self.heure}"

class Consultation(models.Model):
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='consultations_patient')
    medecin = models.ForeignKey(User, on_delete=models.CASCADE, related_name='consultations_medecin', null=True, blank=True)
    rendez_vous = models.OneToOneField(RendezVous, on_delete=models.CASCADE, null=True, blank=True)
    date_consultation = models.DateTimeField(auto_now_add=True)
    motif = models.CharField(max_length=255, blank=True)
    symptomes = models.TextField(blank=True)
    examen = models.TextField(blank=True)
    diagnostic = models.TextField(blank=True)
    conclusion = models.TextField(blank=True)
    ordonnance = models.TextField(blank=True)
    instructions = models.TextField(blank=True)
    lien_video = models.URLField(blank=True)

    def __str__(self):
        return f"Consultation de {self.patient.username} avec Dr {self.medecin.username} le {self.date_consultation.strftime('%Y-%m-%d')}"

class Paiement(models.Model):
    consultation = models.ForeignKey(Consultation, on_delete=models.CASCADE)
    montant = models.DecimalField(max_digits=8, decimal_places=2)
    date_paiement = models.DateTimeField(auto_now_add=True)
    statut = models.CharField(max_length=20, choices=[
        ('en_attente', 'En attente'),
        ('payé', 'Payé'),
        ('échoué', 'Échoué')
    ], default='en_attente')

    def __str__(self):
        return f"Paiement {self.consultation.id} - {self.montant}€"


class MaladieChronique(models.Model):
    nom = models.CharField(max_length=100)
    description = models.TextField()
    
    def __str__(self):
        return self.nom


class ConseilSante(models.Model):
    CATEGORIE_CHOICES = [
        ('alimentation', 'Alimentation'),
        ('activite_physique', 'Activité physique'),
        ('medicaments', 'Médicaments'),
        ('mode_de_vie', 'Mode de vie'),
        ('prevention', 'Prévention'),
        ('general', 'Général')
    ]
    
    titre = models.CharField(max_length=200)
    contenu = models.TextField()
    categorie = models.CharField(max_length=50, choices=CATEGORIE_CHOICES, default='general')
    maladie = models.ForeignKey(MaladieChronique, on_delete=models.CASCADE, related_name='conseils')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    image = models.ImageField(upload_to='conseils/', null=True, blank=True)
    
    def __str__(self):
        return f"{self.titre} ({self.maladie.nom})"

class Historique(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    action = models.CharField(max_length=255)
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.action} - {self.date.strftime('%Y-%m-%d %H:%M')}"

class Message(models.Model):
    expediteur = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='messages_envoyes')
    destinataire = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='messages_recus')
    contenu = models.TextField()
    date_envoi = models.DateTimeField(default=timezone.now)
    lu = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.expediteur} → {self.destinataire} ({self.date_envoi})"