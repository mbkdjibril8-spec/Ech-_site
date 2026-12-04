"""Remplace le logo du site (menu, pied de page, icône d'onglet).

Mode d'emploi :
    python manage.py changer_logo "C:\\chemin\\vers\\mon-logo.png"

Sans chemin, la commande prend le fichier « logo/logo.png » (ou .jpg) à la racine du projet.
L'image doit être carrée ou presque ; les marges blanches autour sont retirées automatiquement.
"""
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from PIL import Image, ImageChops, ImageDraw, ImageOps

BASE = Path(settings.BASE_DIR)
SORTIE = BASE / "static" / "img"
# nom du fichier -> taille en pixels
DECLINAISONS = {"logo.png": 512, "favicon.png": 64, "apple-touch-icon.png": 180}


def retirer_marges(image):
    """Recadre sur le logo en ignorant le fond uni (blanc) qui l'entoure."""
    fond = Image.new("RGB", image.size, image.getpixel((1, 1)))
    ecart = ImageChops.difference(image, fond).convert("L").point(lambda v: 255 if v > 24 else 0)
    cadre = ecart.getbbox()
    return image.crop(cadre) if cadre else image


def arrondir(image, rayon_pct):
    """Coins arrondis transparents, pour que le logo se pose proprement sur fond sombre."""
    cote = min(image.size)
    image = ImageOps.fit(image, (cote, cote), centering=(0.5, 0.5))
    echelle = 4  # masque dessiné en grand puis réduit : bords lisses
    masque = Image.new("L", (cote * echelle, cote * echelle), 0)
    marge = int(cote * echelle * 0.008)  # rogne le liseré clair laissé par le fond
    ImageDraw.Draw(masque).rounded_rectangle(
        (marge, marge, cote * echelle - marge, cote * echelle - marge),
        radius=int(cote * echelle * rayon_pct / 100), fill=255,
    )
    image = image.convert("RGBA")
    image.putalpha(masque.resize((cote, cote), Image.LANCZOS))
    return image


class Command(BaseCommand):
    help = "Remplace le logo du site à partir d'une image (PNG ou JPG)."

    def add_arguments(self, parser):
        parser.add_argument("chemin", nargs="?", help="Chemin de l'image du logo")
        parser.add_argument("--rayon", type=float, default=11, help="Arrondi des coins en %% du côté (0 = carré)")
        parser.add_argument("--sans-recadrage", action="store_true", help="Ne pas retirer les marges")

    def handle(self, *args, **options):
        if options["chemin"]:
            source = Path(options["chemin"])
        else:
            candidats = [p for p in sorted((BASE / "logo").glob("logo.*")) if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}]
            source = candidats[0] if candidats else None
        if not source or not source.exists():
            raise CommandError("Image introuvable. Indiquez son chemin ou déposez-la dans logo/logo.png")

        image = ImageOps.exif_transpose(Image.open(source))
        transparent = image.mode in ("RGBA", "LA") and image.getchannel("A").getextrema()[0] < 255
        if transparent:  # déjà détouré : on le garde tel quel
            image = ImageOps.contain(image.convert("RGBA"), (1024, 1024))
            carre = Image.new("RGBA", (max(image.size),) * 2, (0, 0, 0, 0))
            carre.paste(image, ((carre.width - image.width) // 2, (carre.height - image.height) // 2))
            image = carre
        else:
            image = image.convert("RGB")
            if not options["sans_recadrage"]:
                image = retirer_marges(image)
            image = arrondir(image, options["rayon"])

        SORTIE.mkdir(parents=True, exist_ok=True)
        for nom, taille in DECLINAISONS.items():
            image.resize((taille, taille), Image.LANCZOS).save(SORTIE / nom, optimize=True)

        # On garde l'original pour pouvoir régénérer plus tard
        (BASE / "logo").mkdir(exist_ok=True)
        archive = BASE / "logo" / f"logo{source.suffix.lower()}"
        if source.resolve() != archive.resolve():
            archive.write_bytes(source.read_bytes())

        self.stdout.write(self.style.SUCCESS(
            "Logo remplacé : " + ", ".join(DECLINAISONS) + ". Rechargez le site avec Ctrl+F5."
        ))
