from django.db import models


class DemandeInscription(models.Model):
    class Profil(models.TextChoices):
        ETUDIANT = "etudiant", "Étudiant / débutant"
        PROFESSIONNEL = "pro", "Professionnel"

    class Modalite(models.TextChoices):
        EN_LIGNE = "en_ligne", "En ligne"
        PRESENTIEL = "presentiel", "En présentiel (Keur Massar)"

    class Statut(models.TextChoices):
        NOUVELLE = "nouvelle", "Nouvelle"
        CONTACTEE = "contactee", "Contactée"
        CONFIRMEE = "confirmee", "Confirmée (frais payés)"
        ANNULEE = "annulee", "Annulée"

    prenom = models.CharField("prénom", max_length=80)
    nom = models.CharField(max_length=80)
    telephone = models.CharField("téléphone", max_length=30)
    email = models.EmailField(blank=True)
    formation = models.ForeignKey("formations.Formation", on_delete=models.PROTECT, related_name="demandes")
    cohorte = models.ForeignKey(
        "formations.Cohorte", on_delete=models.SET_NULL, null=True, blank=True, related_name="demandes"
    )
    profil = models.CharField(max_length=20, choices=Profil.choices, default=Profil.ETUDIANT)
    modalite = models.CharField("modalité", max_length=20, choices=Modalite.choices, default=Modalite.PRESENTIEL)
    message = models.TextField(blank=True)
    statut = models.CharField(max_length=20, choices=Statut.choices, default=Statut.NOUVELLE)
    cree_le = models.DateTimeField("reçue le", auto_now_add=True)

    class Meta:
        ordering = ["-cree_le"]
        verbose_name = "demande d'inscription"
        verbose_name_plural = "demandes d'inscription"

    def __str__(self):
        return f"{self.prenom} {self.nom} — {self.formation}"

    @property
    def tarif(self):
        f = self.formation
        return f.prix_professionnel if self.profil == self.Profil.PROFESSIONNEL else f.prix_etudiant

    @property
    def frais(self):
        taux = self.cohorte.taux_frais_inscription if self.cohorte else 25
        return self.formation.frais_inscription(self.tarif, taux)


class MessageContact(models.Model):
    nom = models.CharField(max_length=120)
    email = models.EmailField(blank=True)
    telephone = models.CharField("téléphone", max_length=30, blank=True)
    sujet = models.CharField(max_length=160)
    message = models.TextField()
    traite = models.BooleanField("traité", default=False)
    cree_le = models.DateTimeField("reçu le", auto_now_add=True)

    class Meta:
        ordering = ["-cree_le"]
        verbose_name = "message de contact"
        verbose_name_plural = "messages de contact"

    def __str__(self):
        return f"{self.nom} — {self.sujet}"
