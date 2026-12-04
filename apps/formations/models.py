from decimal import Decimal

from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Secteur(models.Model):
    """Pôle de formation (ex. « Comptabilité, Fiscalité & Finance »)."""

    nom = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    accroche = models.CharField(max_length=255, blank=True)
    ordre = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["ordre", "nom"]
        verbose_name = "secteur"

    def __str__(self):
        return self.nom

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nom)
        super().save(*args, **kwargs)


class FormationQuerySet(models.QuerySet):
    def actives(self):
        return self.filter(est_active=True).select_related("secteur")


class Formation(models.Model):
    secteur = models.ForeignKey(Secteur, on_delete=models.PROTECT, related_name="formations")
    titre = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    ordre = models.PositiveSmallIntegerField(default=0, help_text="Numéro affiché dans le catalogue.")
    objectif = models.TextField()
    public_cible = models.TextField(help_text="Un profil par ligne.")
    image = models.ImageField(upload_to="formations/", blank=True)

    duree_semaines = models.PositiveSmallIntegerField(default=8)
    seances_par_semaine = models.PositiveSmallIntegerField(default=2)
    volume_horaire = models.PositiveSmallIntegerField(help_text="Durée totale en heures.")

    prix_etudiant = models.PositiveIntegerField("tarif étudiant / débutant (FCFA)")
    prix_professionnel = models.PositiveIntegerField("tarif professionnel (FCFA)")
    tarif_mensuel = models.BooleanField(
        default=True,
        help_text="Coché : tarifs par mois. Décoché : tarif unique pour tout le programme.",
    )

    est_nouveau = models.BooleanField("badge « Nouveau »", default=False)
    est_active = models.BooleanField(default=True)

    objects = FormationQuerySet.as_manager()

    class Meta:
        ordering = ["ordre", "titre"]
        verbose_name = "formation"

    def __str__(self):
        return self.titre

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.titre)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("formations:detail", args=[self.slug])

    @property
    def duree_mois(self):
        return max(1, round(self.duree_semaines / 4))

    @property
    def publics(self):
        return [line.strip(" -•▪") for line in self.public_cible.splitlines() if line.strip()]

    def cout_total(self, prix):
        return prix * self.duree_mois if self.tarif_mensuel else prix

    def frais_inscription(self, prix, taux=Decimal("25")):
        return int(self.cout_total(prix) * Decimal(taux) / 100)

    @property
    def frais_etudiant(self):
        return self.frais_inscription(self.prix_etudiant)

    @property
    def frais_professionnel(self):
        return self.frais_inscription(self.prix_professionnel)


class Cohorte(models.Model):
    nom = models.CharField(max_length=80, help_text="Ex. « Cohorte 4 »")
    date_debut = models.DateField(
        "date de démarrage", null=True, blank=True, help_text="Laisser vide tant que la date n'est pas fixée."
    )
    en_ligne = models.BooleanField("formation en ligne", default=True)
    presentiel = models.BooleanField("formation en présentiel", default=True)
    lieu = models.CharField(max_length=120, default="Keur Massar")
    taux_frais_inscription = models.DecimalField(
        "frais d'inscription (% du coût total)", max_digits=5, decimal_places=2, default=Decimal("25")
    )
    inscriptions_ouvertes = models.BooleanField(default=True)
    places_limitees = models.BooleanField("places limitées", default=True)
    formations = models.ManyToManyField(Formation, related_name="cohortes", blank=True)

    class Meta:
        ordering = ["-id"]
        verbose_name = "cohorte"

    def __str__(self):
        return self.nom

    @property
    def a_demarre(self):
        from django.utils import timezone

        return bool(self.date_debut) and self.date_debut <= timezone.localdate()

    @classmethod
    def courante(cls):
        ouverte = cls.objects.filter(inscriptions_ouvertes=True).first()
        return ouverte or cls.objects.first()
