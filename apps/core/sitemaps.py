from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from apps.formations.models import Formation


class PagesSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.8

    def items(self):
        return ["core:accueil", "formations:catalogue", "core:a_propos", "core:temoignages", "inscriptions:inscription",
                "inscriptions:contact"]

    def location(self, item):
        return reverse(item)


class FormationsSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.9

    def items(self):
        return Formation.objects.actives()


sitemaps = {"pages": PagesSitemap, "formations": FormationsSitemap}
