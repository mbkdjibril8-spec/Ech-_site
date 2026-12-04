"""Ouvre une nouvelle cohorte et ferme les inscriptions des précédentes.

Exemples :
    python manage.py ouvrir_cohorte "Cohorte 5"
    python manage.py ouvrir_cohorte "Cohorte 5" --date 2027-01-09
"""
from datetime import date

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.formations.models import Cohorte, Formation


class Command(BaseCommand):
    help = "Crée (ou met à jour) une cohorte, lui rattache les formations actives et ferme les autres."

    def add_arguments(self, parser):
        parser.add_argument("nom", help='Nom de la cohorte, ex. "Cohorte 5"')
        parser.add_argument("--date", help="Date de démarrage AAAA-MM-JJ (facultatif : « date à venir » sinon)")

    @transaction.atomic
    def handle(self, *args, **options):
        debut = None
        if options["date"]:
            try:
                debut = date.fromisoformat(options["date"])
            except ValueError as exc:
                raise CommandError("Date invalide : utilisez le format AAAA-MM-JJ.") from exc

        precedente = Cohorte.objects.exclude(nom=options["nom"]).first()
        defaults = {"inscriptions_ouvertes": True}
        if debut:
            defaults["date_debut"] = debut
        if precedente:  # on reprend les modalités de la cohorte précédente
            defaults.update(lieu=precedente.lieu, en_ligne=precedente.en_ligne, presentiel=precedente.presentiel,
                            taux_frais_inscription=precedente.taux_frais_inscription)
        cohorte, creee = Cohorte.objects.update_or_create(nom=options["nom"], defaults=defaults)
        if creee:
            cohorte.formations.set(Formation.objects.filter(est_active=True))

        fermees = Cohorte.objects.exclude(pk=cohorte.pk).filter(inscriptions_ouvertes=True).update(
            inscriptions_ouvertes=False
        )
        quand = f"démarrage le {cohorte.date_debut:%d/%m/%Y}" if cohorte.date_debut else "date à venir"
        self.stdout.write(self.style.SUCCESS(
            f"{cohorte} {'créée' if creee else 'mise à jour'} ({quand}, {cohorte.formations.count()} formations). "
            f"{fermees} cohorte(s) précédente(s) fermée(s)."
        ))
