from django.db.models import Prefetch
from django.shortcuts import get_object_or_404, render

from .models import Cohorte, Formation, Secteur


def catalogue(request):
    secteurs = Secteur.objects.prefetch_related(
        Prefetch("formations", queryset=Formation.objects.filter(est_active=True))
    )
    return render(request, "formations/catalogue.html", {
        "secteurs": secteurs,
        "cohorte": Cohorte.courante(),
        "secteur_actif": request.GET.get("secteur", ""),
    })


def detail(request, slug):
    formation = get_object_or_404(Formation.objects.actives(), slug=slug)
    autres = Formation.objects.actives().filter(secteur=formation.secteur).exclude(pk=formation.pk)[:3]
    return render(request, "formations/detail.html", {
        "formation": formation,
        "autres": autres,
        "cohorte": Cohorte.courante(),
    })
