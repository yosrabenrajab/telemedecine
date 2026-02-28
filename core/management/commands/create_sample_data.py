from django.core.management.base import BaseCommand
from core.models import MaladieChronique, ConseilSante

class Command(BaseCommand):
    help = 'Crée des données d\'exemple pour les maladies chroniques et les conseils de santé'

    def handle(self, *args, **options):
        # Créer des maladies chroniques
        maladies = [
            {
                'nom': 'Diabète',
                'description': 'Le diabète est une maladie chronique qui apparaît lorsque le pancréas ne produit pas suffisamment d\'insuline ou que l\'organisme n\'utilise pas correctement l\'insuline qu\'il produit.'
            },
            {
                'nom': 'Hypertension',
                'description': 'L\'hypertension artérielle est une maladie chronique définie par une pression artérielle trop élevée.'
            },
            {
                'nom': 'Asthme',
                'description': 'L\'asthme est une maladie chronique qui touche les voies respiratoires, caractérisée par une inflammation et un rétrécissement des bronches.'
            },
            {
                'nom': 'Arthrite',
                'description': 'L\'arthrite est une inflammation des articulations qui peut causer des douleurs et des raideurs.'
            },
            {
                'nom': 'Maladie cardiaque',
                'description': 'Les maladies cardiaques regroupent différentes affections qui touchent le cœur et les vaisseaux sanguins.'
            }
        ]

        for maladie_data in maladies:
            maladie, created = MaladieChronique.objects.get_or_create(
                nom=maladie_data['nom'],
                defaults={'description': maladie_data['description']}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Maladie créée: {maladie.nom}'))
            else:
                self.stdout.write(self.style.WARNING(f'Maladie existante: {maladie.nom}'))

        # Créer des conseils de santé
        diabete = MaladieChronique.objects.get(nom='Diabète')
        hypertension = MaladieChronique.objects.get(nom='Hypertension')
        asthme = MaladieChronique.objects.get(nom='Asthme')
        arthrite = MaladieChronique.objects.get(nom='Arthrite')
        cardiaque = MaladieChronique.objects.get(nom='Maladie cardiaque')

        conseils = [
            {
                'titre': 'Contrôler sa glycémie régulièrement',
                'contenu': 'Il est essentiel de contrôler votre glycémie régulièrement pour maintenir un bon équilibre. Utilisez un glucomètre pour mesurer votre taux de sucre dans le sang plusieurs fois par jour, selon les recommandations de votre médecin. Tenez un journal de vos mesures pour suivre les tendances et ajuster votre traitement si nécessaire.',
                'categorie': 'general',
                'maladie': diabete
            },
            {
                'titre': 'Alimentation adaptée pour les diabétiques',
                'contenu': 'Privilégiez les aliments à faible indice glycémique comme les légumes, les légumineuses et les céréales complètes. Limitez les sucres rapides et les aliments transformés. Répartissez vos repas tout au long de la journée pour éviter les pics de glycémie. Consultez un nutritionniste pour établir un plan alimentaire personnalisé.',
                'categorie': 'alimentation',
                'maladie': diabete
            },
            {
                'titre': 'Activité physique et diabète',
                'contenu': 'L\'exercice régulier aide à réguler la glycémie en augmentant la sensibilité à l\'insuline. Visez au moins 150 minutes d\'activité modérée par semaine, comme la marche rapide, la natation ou le vélo. Vérifiez votre glycémie avant, pendant et après l\'exercice, surtout au début de votre programme d\'activité physique.',
                'categorie': 'activite_physique',
                'maladie': diabete
            },
            {
                'titre': 'Réduire sa consommation de sel',
                'contenu': 'Limitez votre consommation de sel à moins de 5g par jour. Évitez les aliments transformés qui contiennent beaucoup de sodium caché. Utilisez des herbes et des épices pour assaisonner vos plats plutôt que du sel. Lisez attentivement les étiquettes nutritionnelles pour identifier les aliments riches en sodium.',
                'categorie': 'alimentation',
                'maladie': hypertension
            },
            {
                'titre': 'Mesurer sa tension artérielle à domicile',
                'contenu': 'Mesurez régulièrement votre tension artérielle à domicile avec un tensiomètre électronique. Prenez la mesure au même moment de la journée, de préférence le matin avant de prendre vos médicaments et le soir. Restez assis calmement pendant 5 minutes avant de prendre la mesure. Notez les résultats dans un carnet pour les partager avec votre médecin.',
                'categorie': 'general',
                'maladie': hypertension
            },
            {
                'titre': 'Gérer son stress pour contrôler l\'hypertension',
                'contenu': 'Le stress chronique peut contribuer à l\'hypertension. Pratiquez des techniques de relaxation comme la méditation, la respiration profonde ou le yoga. Essayez de dormir suffisamment (7-8 heures par nuit) et maintenez un équilibre entre vie professionnelle et personnelle. Envisagez de consulter un psychologue si vous avez du mal à gérer votre stress.',
                'categorie': 'mode_de_vie',
                'maladie': hypertension
            },
            {
                'titre': 'Identifier et éviter les déclencheurs d\'asthme',
                'contenu': 'Apprenez à reconnaître ce qui déclenche vos crises d\'asthme : allergènes (acariens, pollens, poils d\'animaux), pollution, exercice physique, air froid, infections respiratoires, etc. Tenez un journal de vos symptômes pour identifier les schémas. Adaptez votre environnement pour minimiser l\'exposition aux déclencheurs identifiés.',
                'categorie': 'prevention',
                'maladie': asthme
            },
            {
                'titre': 'Utiliser correctement son inhalateur',
                'contenu': 'L\'efficacité de votre traitement dépend de la bonne utilisation de votre inhalateur. Demandez à votre médecin ou pharmacien de vous montrer la technique correcte. Rincez-vous la bouche après avoir utilisé un inhalateur contenant des corticostéroïdes pour éviter les infections buccales. Vérifiez régulièrement la date d\'expiration de votre inhalateur.',
                'categorie': 'medicaments',
                'maladie': asthme
            },
            {
                'titre': 'Plan d\'action en cas de crise d\'asthme',
                'contenu': 'Élaborez avec votre médecin un plan d\'action écrit pour savoir quoi faire en cas d\'aggravation des symptômes. Ce plan doit indiquer quand et comment ajuster votre traitement, et quand consulter en urgence. Gardez toujours sur vous votre inhalateur de secours et assurez-vous que vos proches connaissent votre plan d\'action.',
                'categorie': 'general',
                'maladie': asthme
            },
            {
                'titre': 'Exercices pour soulager l\'arthrite',
                'contenu': 'Des exercices doux et réguliers peuvent aider à réduire la douleur et améliorer la mobilité. Privilégiez les activités à faible impact comme la natation, le vélo stationnaire ou le tai-chi. Commencez doucement et augmentez progressivement l\'intensité. Échauffez-vous toujours avant l\'exercice et étirez-vous après pour éviter les blessures.',
                'categorie': 'activite_physique',
                'maladie': arthrite
            },
            {
                'titre': 'Alimentation anti-inflammatoire',
                'contenu': 'Certains aliments peuvent aider à réduire l\'inflammation liée à l\'arthrite. Consommez des aliments riches en oméga-3 (poissons gras, noix, graines de lin), des fruits et légumes colorés, des épices anti-inflammatoires (curcuma, gingembre). Limitez les aliments transformés, les sucres raffinés et les graisses saturées qui peuvent augmenter l\'inflammation.',
                'categorie': 'alimentation',
                'maladie': arthrite
            },
            {
                'titre': 'Techniques de gestion de la douleur arthritique',
                'contenu': 'Outre les médicaments, plusieurs techniques peuvent vous aider à gérer la douleur : application de chaleur ou de froid, massages doux, acupuncture, techniques de relaxation. Utilisez des aides techniques (ouvre-bocaux, barres d\'appui) pour réduire la tension sur vos articulations pendant les activités quotidiennes.',
                'categorie': 'mode_de_vie',
                'maladie': arthrite
            },
            {
                'titre': 'Alimentation pour un cœur en santé',
                'contenu': 'Adoptez un régime de type méditerranéen : beaucoup de fruits, légumes, céréales complètes, légumineuses, poissons gras et huile d\'olive. Limitez les viandes rouges, les aliments ultra-transformés et les graisses saturées. Réduisez votre consommation de sel et de sucres ajoutés. Privilégiez les cuissons à la vapeur, à l\'eau ou au four plutôt que les fritures.',
                'categorie': 'alimentation',
                'maladie': cardiaque
            },
            {
                'titre': 'Activité physique adaptée aux cardiaques',
                'contenu': 'L\'exercice régulier renforce votre cœur, mais doit être adapté à votre condition. Consultez votre cardiologue avant de commencer un programme d\'exercice. Privilégiez les activités d\'endurance modérées (marche, vélo, natation) et évitez les efforts intenses ou brefs. Apprenez à reconnaître les signes d\'alerte pendant l\'effort (douleur thoracique, essoufflement excessif).',
                'categorie': 'activite_physique',
                'maladie': cardiaque
            },
            {
                'titre': 'Gestion des médicaments cardiaques',
                'contenu': 'Prenez vos médicaments exactement comme prescrits, même si vous vous sentez bien. Ne modifiez jamais votre traitement sans avis médical. Utilisez un pilulier pour organiser vos médicaments et éviter les oublis. Informez tous vos médecins et votre pharmacien de l\'ensemble des médicaments que vous prenez pour éviter les interactions médicamenteuses.',
                'categorie': 'medicaments',
                'maladie': cardiaque
            }
        ]

        for conseil_data in conseils:
            conseil, created = ConseilSante.objects.get_or_create(
                titre=conseil_data['titre'],
                defaults={
                    'contenu': conseil_data['contenu'],
                    'categorie': conseil_data['categorie'],
                    'maladie': conseil_data['maladie']
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Conseil créé: {conseil.titre}'))
            else:
                self.stdout.write(self.style.WARNING(f'Conseil existant: {conseil.titre}'))

        self.stdout.write(self.style.SUCCESS('Données d\'exemple créées avec succès!'))
