from django.db import models


class InformationsSite(models.Model):
    """Coordonnées et réseaux, éditables depuis l'admin (une seule ligne)."""

    nom = models.CharField(max_length=120, default="Echelonne Sénégal")
    slogan = models.CharField(
        max_length=200,
        default="Formation accélérée • Conseil en gestion • Digitalisation • Insertion professionnelle",
    )
    telephone_principal = models.CharField("téléphone principal", max_length=30, default="78 484 93 61")
    telephone_secondaire = models.CharField("téléphone secondaire", max_length=30, blank=True, default="77 147 45 50")
    whatsapp = models.CharField(
        max_length=20, default="221784849361", help_text="Format international, sans + ni espaces."
    )
    email = models.EmailField(default="echelonnesenegal@gmail.com")
    adresse = models.CharField(max_length=200, default="Keur Massar, Sénégal")
    facebook = models.URLField(blank=True)
    instagram = models.URLField(blank=True)
    linkedin = models.URLField(blank=True)
    tiktok = models.URLField(blank=True)

    class Meta:
        verbose_name = "informations du site"
        verbose_name_plural = "informations du site"

    def __str__(self):
        return self.nom

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    @property
    def whatsapp_url(self):
        return f"https://wa.me/{self.whatsapp}"

    @property
    def tel_principal_url(self):
        return "tel:+221" + self.telephone_principal.replace(" ", "")


class Service(models.Model):
    """« Autres services » proposés en plus des formations."""

    titre = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    ordre = models.PositiveSmallIntegerField(default=0)
    est_actif = models.BooleanField("actif", default=True)

    class Meta:
        ordering = ["ordre"]

    def __str__(self):
        return self.titre


class Temoignage(models.Model):
    auteur = models.CharField(max_length=120)
    fonction = models.CharField(max_length=160, blank=True, help_text="Ex. « Comptable, Cohorte 3 »")
    texte = models.TextField()
    photo = models.ImageField(upload_to="temoignages/", blank=True)
    est_publie = models.BooleanField("publié", default=False)
    ordre = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["ordre", "-id"]
        verbose_name = "témoignage"

    def __str__(self):
        return self.auteur


class Fondateur(models.Model):
    nom = models.CharField(max_length=120)
    role = models.CharField("rôle", max_length=60, default="Fondateur", help_text="Ex. « Fondateur », « Co-fondateur »")
    titres = models.TextField(help_text="Un titre ou une expertise par ligne.")
    presentation = models.TextField("présentation", blank=True)
    photo = models.ImageField(upload_to="fondateurs/", blank=True, help_text="Affiché en rond : photo carrée, visage centré.")
    linkedin = models.URLField(blank=True)
    ordre = models.PositiveSmallIntegerField(default=0)
    est_visible = models.BooleanField("visible sur le site", default=True)

    class Meta:
        ordering = ["ordre", "id"]
        verbose_name = "fondateur"

    def __str__(self):
        return self.nom

    @property
    def liste_titres(self):
        return [t.strip(" -•") for t in self.titres.splitlines() if t.strip()]

    @property
    def initiales(self):
        return "".join(part[0] for part in self.nom.split()[:2]).upper()
