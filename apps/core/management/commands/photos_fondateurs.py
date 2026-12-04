"""Met à jour les portraits des fondateurs à partir du dossier « photos_fondateurs/ ».

Mode d'emploi :
  1. Déposer la photo dans le dossier photos_fondateurs/ (à la racine du projet),
     nommée comme le fondateur : « DJIBRIL MBACKE.jpg », « Souleymane Niang.png »…
  2. Lancer :  python manage.py photos_fondateurs
"""
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from PIL import Image, ImageOps

from apps.core.models import Fondateur

DOSSIER = Path(settings.BASE_DIR) / "photos_fondateurs"
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
TAILLE = 800


def recadrer_en_carre(image):
    """Portrait vertical : on garde le haut (le visage). Sinon : on centre."""
    largeur, hauteur = image.size
    cote = min(largeur, hauteur)
    gauche = (largeur - cote) // 2
    haut = 0 if hauteur > largeur else (hauteur - cote) // 2
    return image.crop((gauche, haut, gauche + cote, haut + cote))


class Command(BaseCommand):
    help = "Importe les portraits déposés dans photos_fondateurs/ (fichier nommé comme le fondateur)."

    def handle(self, *args, **options):
        DOSSIER.mkdir(exist_ok=True)
        destination = Path(settings.MEDIA_ROOT) / "fondateurs"
        destination.mkdir(parents=True, exist_ok=True)
        fondateurs = {slugify(f.nom): f for f in Fondateur.objects.all()}

        fichiers = sorted(p for p in DOSSIER.iterdir() if p.suffix.lower() in EXTENSIONS)
        if not fichiers:
            self.stdout.write(f"Aucune photo trouvée dans {DOSSIER}.")
            return

        for fichier in fichiers:
            fondateur = fondateurs.get(slugify(fichier.stem))
            if fondateur is None:
                noms = ", ".join(f.nom for f in fondateurs.values())
                self.stdout.write(self.style.WARNING(
                    f"« {fichier.name} » ignoré : aucun fondateur ne porte ce nom (attendus : {noms})."
                ))
                continue

            image = ImageOps.exif_transpose(Image.open(fichier)).convert("RGB")
            image = recadrer_en_carre(image)
            image.thumbnail((TAILLE, TAILLE))

            # La date du fichier dans le nom force les navigateurs à recharger la nouvelle photo.
            nom = f"{slugify(fondateur.nom)}-{int(fichier.stat().st_mtime)}.jpg"
            if fondateur.photo.name == f"fondateurs/{nom}":
                self.stdout.write(f"{fondateur.nom} : photo déjà à jour.")
                continue

            image.save(destination / nom, quality=88, optimize=True, progressive=True)
            ancienne = fondateur.photo.name
            fondateur.photo.name = f"fondateurs/{nom}"
            fondateur.save(update_fields=["photo"])
            if ancienne and ancienne.startswith("fondateurs/"):
                (Path(settings.MEDIA_ROOT) / ancienne).unlink(missing_ok=True)

            self.stdout.write(self.style.SUCCESS(
                f"{fondateur.nom} : photo mise à jour ({image.size[0]} x {image.size[1]} px)."
            ))
