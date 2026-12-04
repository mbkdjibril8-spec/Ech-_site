"""Charge le contenu de la maquette « Cohorte n°4 » (idempotent : relançable sans doublons)."""
from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.core.models import Fondateur, InformationsSite, Service
from apps.formations.models import Cohorte, Formation, Secteur

SECTEURS = [
    ("Gestion, Vente & Logistique",
     "Développer ses compétences humaines, commerciales et organisationnelles."),
    ("Comptabilité, Fiscalité & Finance",
     "Maîtriser les chiffres de l'entreprise : comptabilité, fiscalité et logiciels métiers."),
    ("Bureautique, Digitalisation & Innovation",
     "S'approprier les outils numériques qui font gagner du temps et de la visibilité."),
]

# (secteur, titre, objectif, publics, semaines, heures, prix étudiant, prix pro, mensuel, nouveau)
FORMATIONS = [
    (0, "Développement Personnel",
     "Aider les participants à développer leur confiance en soi, améliorer leur communication et apprendre à "
     "mieux gérer leurs émotions et leur stress afin de gagner en assurance dans la vie personnelle et "
     "professionnelle.",
     ["Débutants souhaitant progresser sur le plan personnel",
      "Étudiants en quête de confiance, de motivation ou de clarté d'objectifs",
      "Salariés souhaitant renforcer leurs compétences relationnelles et émotionnelles"],
     4, 16, 15000, 30000, False, False),
    (0, "Techniques de Vente",
     "Former les participants aux techniques modernes de vente afin de les rendre capables d'identifier les "
     "besoins des clients, de construire un argumentaire efficace, de gérer les objections et de conclure une "
     "vente de manière professionnelle.",
     ["Débutants souhaitant apprendre à vendre efficacement",
      "Étudiants en commerce, marketing ou gestion",
      "Commerçants, vendeurs, agents commerciaux ou salariés en contact avec la clientèle"],
     4, 16, 25000, 40000, True, False),
    (0, "Logistique & Chaîne d'Approvisionnement",
     "Initier les participants aux fondamentaux de la logistique et de la gestion de la chaîne "
     "d'approvisionnement afin de comprendre, organiser et optimiser le flux des marchandises, des "
     "informations et des ressources.",
     ["Débutants intéressés par les métiers de la logistique",
      "Étudiants en gestion, commerce ou supply chain",
      "Professionnels du transport, des achats, des stocks ou de la distribution"],
     8, 32, 30000, 50000, True, False),
    (1, "Comptabilité d'Entreprise",
     "Maîtriser les fondamentaux de la comptabilité d'entreprise, depuis l'enregistrement des opérations "
     "courantes jusqu'à la lecture et l'interprétation des états financiers.",
     ["Étudiants / diplômés en gestion, comptabilité ou finance",
      "Secrétaires comptables ou assistants administratifs",
      "Entrepreneurs et dirigeants de PME",
      "Personnes en reconversion professionnelle"],
     12, 48, 30000, 50000, True, False),
    (1, "Fiscalité d'Entreprise",
     "Initier les participants aux règles essentielles de la fiscalité locale (impôt sur le revenu, impôt sur "
     "les sociétés, TVA, retenues à la source...) afin de comprendre les obligations fiscales et remplir des "
     "déclarations simples.",
     ["Débutants sans connaissance fiscale souhaitant se former",
      "Salariés : collaborateurs administratifs, comptables, gestionnaires",
      "Étudiants en gestion, droit, économie ou en reconversion"],
     12, 48, 30000, 50000, True, False),
    (1, "Sage Comptabilité",
     "Renforcer les compétences comptables des participants en combinant l'usage du logiciel Sage et la "
     "maîtrise des bases de la comptabilité générale : configuration, saisie des écritures, gestion des "
     "journaux et suivi bancaire.",
     ["Débutants en comptabilité souhaitant s'initier à un logiciel professionnel",
      "Étudiants en gestion, finance ou comptabilité",
      "Comptables et gestionnaires en activité"],
     8, 32, 40000, 70000, True, False),
    (1, "Odoo Comptabilité",
     "Permettre aux participants de maîtriser le module Comptabilité du logiciel Odoo afin de gérer les "
     "opérations comptables d'une entreprise de façon numérique : facturation, journal, TVA, états "
     "financiers, suivi client/fournisseur.",
     ["Débutants en comptabilité souhaitant s'initier à un logiciel professionnel",
      "Étudiants en gestion, finance ou comptabilité",
      "Comptables, gestionnaires, entrepreneurs utilisant ou souhaitant utiliser Odoo"],
     8, 32, 50000, 80000, True, False),
    (1, "Sage Paie, RH",
     "Maîtriser la gestion de la paie et des ressources humaines à l'aide du logiciel Sage : automatiser le "
     "calcul des salaires et des déclarations sociales, gérer congés/absences/contrats, générer des bulletins "
     "de paie conformes.",
     ["Comptables et gestionnaires de paie",
      "Responsables RH et assistants administratifs",
      "Étudiants en comptabilité, gestion ou ressources humaines"],
     8, 32, 60000, 100000, True, False),
    (1, "Power BI",
     "Former les participants à l'utilisation de Power BI pour analyser et visualiser les données financières "
     "et comptables : importation des balances, création de tableaux de bord financiers et automatisation "
     "des reportings.",
     ["Comptables et responsables financiers",
      "Étudiants en comptabilité / gestion",
      "Entrepreneurs souhaitant transformer leurs données en outils d'aide à la décision"],
     8, 32, 60000, 100000, True, False),
    (2, "Bureautique",
     "Donner aux participants les compétences de base pour utiliser efficacement les outils bureautiques "
     "essentiels (Word, Excel, PowerPoint), afin de gagner en productivité dans un cadre scolaire, "
     "professionnel ou entrepreneurial.",
     ["Débutants souhaitant maîtriser les outils bureautiques",
      "Étudiants préparant des rapports, mémoires, présentations",
      "Salariés, assistants, entrepreneurs produisant des documents de travail"],
     8, 32, 30000, 50000, True, False),
    (2, "Microsoft Excel",
     "Permettre aux participants de maîtriser les fonctions essentielles d'Excel pour créer des tableaux "
     "dynamiques, automatiser des calculs, analyser des données et produire des documents professionnels.",
     ["Débutants souhaitant apprendre à utiliser Excel efficacement",
      "Étudiants en gestion, finance, ingénierie, statistiques",
      "Professionnels (assistants, comptables, gestionnaires, commerciaux…)"],
     8, 32, 30000, 50000, True, False),
    (2, "Marketing Digital & Réseaux Sociaux",
     "Initier les participants aux bases du marketing digital pour promouvoir efficacement une activité ou un "
     "projet sur les réseaux sociaux : création de visuels percutants (affiches, posts, flyers), gestion de "
     "pages professionnelles (Facebook, Instagram, WhatsApp Business) et bonnes pratiques de publication.",
     ["Entrepreneurs et commerçants souhaitant développer leur visibilité en ligne",
      "Étudiants et jeunes diplômés intéressés par le marketing et la communication digitale",
      "Salariés en charge de la communication ou des réseaux sociaux de leur structure"],
     8, 32, 30000, 50000, True, True),
    (2, "Intelligence Artificielle appliquée aux Affaires",
     "Initier les participants à l'utilisation pratique des outils d'intelligence artificielle (ChatGPT, "
     "Copilot, générateurs de contenu et d'automatisation) pour gagner en productivité, améliorer la gestion, "
     "le marketing, la rédaction professionnelle et la prise de décision.",
     ["Entrepreneurs et porteurs de projet souhaitant intégrer l'IA dans leur activité",
      "Étudiants et jeunes diplômés voulant se différencier sur le marché de l'emploi",
      "Salariés et professionnels cherchant à automatiser des tâches et gagner en productivité"],
     8, 32, 35000, 60000, True, True),
]

SERVICES = [
    "Assistance comptable",
    "Élaboration de business plan",
    "Paramétrage de logiciels de gestion",
    "Cours de renforcement",
]

FONDATEURS = [
    ("Souleymane Niang", "Fondateur",
     ["Auditeur et analyste comptable", "Formateur"],
     "Auditeur et analyste comptable, Souleymane a fondé Echelonne Sénégal et y intervient comme formateur."),
    ("Djibril Mbacke", "Co-fondateur",
     ["Consultant BI, EPM, SI Finance, FP&A"],
     "Consultant en Business Intelligence, EPM, systèmes d'information Finance et FP&A, Djibril est co-fondateur "
     "d'Echelonne Sénégal."),
]


class Command(BaseCommand):
    help = "Charge les secteurs, formations, services et la Cohorte 4 depuis la maquette."

    @transaction.atomic
    def handle(self, *args, **options):
        InformationsSite.load()

        secteurs = []
        for i, (nom, accroche) in enumerate(SECTEURS, start=1):
            secteur, _ = Secteur.objects.update_or_create(nom=nom, defaults={"accroche": accroche, "ordre": i})
            secteurs.append(secteur)

        formations = []
        for i, (s, titre, objectif, publics, semaines, heures, etu, pro, mensuel, nouveau) in enumerate(
            FORMATIONS, start=1
        ):
            formation, _ = Formation.objects.update_or_create(
                titre=titre,
                defaults={
                    "secteur": secteurs[s], "ordre": i, "objectif": objectif,
                    "public_cible": "\n".join(publics), "duree_semaines": semaines,
                    "seances_par_semaine": 2, "volume_horaire": heures, "prix_etudiant": etu,
                    "prix_professionnel": pro, "tarif_mensuel": mensuel, "est_nouveau": nouveau,
                },
            )
            formations.append(formation)

        for i, titre in enumerate(SERVICES, start=1):
            Service.objects.update_or_create(titre=titre, defaults={"ordre": i})

        # get_or_create : ne jamais écraser une présentation retouchée dans l'admin
        for i, (nom, role, titres, presentation) in enumerate(FONDATEURS, start=1):
            Fondateur.objects.get_or_create(
                nom=nom,
                defaults={"role": role, "titres": "\n".join(titres), "presentation": presentation, "ordre": i},
            )

        cohorte, _ = Cohorte.objects.update_or_create(
            nom="Cohorte 4", defaults={"date_debut": date(2026, 10, 3), "lieu": "Keur Massar"}
        )
        cohorte.formations.set(formations)

        self.stdout.write(self.style.SUCCESS(
            f"{len(secteurs)} secteurs, {len(formations)} formations, {len(SERVICES)} services et la {cohorte} chargés."
        ))
