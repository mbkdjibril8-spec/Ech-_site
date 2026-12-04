from django.contrib import messages
from django.shortcuts import redirect, render

from apps.formations.models import Cohorte, Formation

from .forms import DemandeInscriptionForm, MessageContactForm
from .notifications import notifier_equipe


def inscription(request):
    cohorte = Cohorte.courante()
    initial = {}
    slug = request.GET.get("formation")
    if slug:
        initial["formation"] = Formation.objects.filter(slug=slug).first()

    form = DemandeInscriptionForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        demande = form.save(commit=False)
        demande.cohorte = cohorte
        demande.save()
        notifier_equipe(
            f"Nouvelle inscription — {demande.formation}",
            [
                f"{demande.prenom} {demande.nom}",
                f"Téléphone : {demande.telephone}",
                f"E-mail : {demande.email or '-'}",
                f"Formation : {demande.formation} ({demande.get_profil_display()}, {demande.get_modalite_display()})",
                f"Cohorte : {cohorte or '-'}",
                f"Frais d'inscription : {demande.frais} FCFA",
                "",
                demande.message,
            ],
        )
        request.session["derniere_demande"] = demande.pk
        return redirect("inscriptions:merci")

    return render(request, "inscriptions/inscription.html", {"form": form, "cohorte": cohorte})


def merci(request):
    from .models import DemandeInscription

    demande = DemandeInscription.objects.filter(pk=request.session.get("derniere_demande")).first()
    return render(request, "inscriptions/merci.html", {"demande": demande})


def contact(request):
    form = MessageContactForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        msg = form.save()
        notifier_equipe(
            f"Message de contact — {msg.sujet}",
            [f"{msg.nom}", f"Téléphone : {msg.telephone or '-'}", f"E-mail : {msg.email or '-'}", "", msg.message],
        )
        messages.success(request, "Merci, votre message a bien été envoyé. Nous vous répondons rapidement.")
        return redirect("inscriptions:contact")
    return render(request, "inscriptions/contact.html", {"form": form})
