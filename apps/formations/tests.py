from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from apps.inscriptions.models import DemandeInscription

from .models import Formation


class CatalogueTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_cohorte4", verbosity=0)

    def test_maquette_chargee(self):
        self.assertEqual(Formation.objects.count(), 13)

    def test_frais_inscription_conformes_a_la_maquette(self):
        attendus = {"Développement Personnel": 3750, "Techniques de Vente": 6250,
                    "Comptabilité d'Entreprise": 22500, "Power BI": 30000}
        for titre, frais in attendus.items():
            self.assertEqual(Formation.objects.get(titre=titre).frais_etudiant, frais, titre)

    def test_pages_publiques(self):
        f = Formation.objects.first()
        for url in ["/", reverse("formations:catalogue"), f.get_absolute_url(), "/a-propos/", "/temoignages/",
                    "/inscription/", "/contact/", "/sitemap.xml", "/robots.txt"]:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_inscription_enregistree(self):
        f = Formation.objects.get(titre="Power BI")
        reponse = self.client.post(reverse("inscriptions:inscription"), {
            "prenom": "Awa", "nom": "Diop", "telephone": "770000000", "formation": f.pk,
            "profil": "pro", "modalite": "en_ligne",
        })
        self.assertRedirects(reponse, reverse("inscriptions:merci"))
        demande = DemandeInscription.objects.get()
        self.assertEqual(demande.cohorte.nom, "Cohorte 4")
        self.assertEqual(demande.frais, 50000)

    def test_robot_bloque_par_le_champ_piege(self):
        f = Formation.objects.first()
        self.client.post(reverse("inscriptions:inscription"), {
            "prenom": "Bot", "nom": "Bot", "telephone": "1", "formation": f.pk,
            "profil": "pro", "modalite": "en_ligne", "site_web": "http://spam",
        })
        self.assertEqual(DemandeInscription.objects.count(), 0)
