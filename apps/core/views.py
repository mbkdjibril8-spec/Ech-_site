from django.db.models import Min, Prefetch
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_GET

from apps.formations.models import Cohorte, Formation, Secteur

from .models import Fondateur, Service, Temoignage


def accueil(request):
    secteurs = Secteur.objects.prefetch_related(
        Prefetch("formations", queryset=Formation.objects.filter(est_active=True))
    ).annotate(prix_min=Min("formations__prix_etudiant")).order_by("ordre")
    return render(request, "core/accueil.html", {
        "secteurs": secteurs,
        "cohorte": Cohorte.courante(),
        "nouveautes": Formation.objects.actives().filter(est_nouveau=True),
        "nb_formations": Formation.objects.actives().count(),
        "services": Service.objects.filter(est_actif=True),
        "temoignages": Temoignage.objects.filter(est_publie=True)[:3],
        "fondateurs": Fondateur.objects.filter(est_visible=True),
    })


def a_propos(request):
    return render(request, "core/a_propos.html", {
        "services": Service.objects.filter(est_actif=True),
        "fondateurs": Fondateur.objects.filter(est_visible=True),
    })


def temoignages(request):
    return render(request, "core/temoignages.html", {"temoignages": Temoignage.objects.filter(est_publie=True)})


@require_GET
def robots_txt(request):
    lines = [
        "User-agent: *",
        "Disallow: /admin/",
        f"Sitemap: {request.build_absolute_uri(reverse('sitemap'))}",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain")
