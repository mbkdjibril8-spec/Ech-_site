import csv

from django.contrib import admin
from django.http import HttpResponse

from .models import DemandeInscription, MessageContact


@admin.action(description="Exporter la sélection en CSV (Excel)")
def exporter_csv(modeladmin, request, queryset):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="inscriptions.csv"'
    response.write("﻿")  # BOM pour qu'Excel lise les accents
    writer = csv.writer(response, delimiter=";")
    writer.writerow(["Reçue le", "Prénom", "Nom", "Téléphone", "E-mail", "Formation", "Cohorte",
                     "Profil", "Modalité", "Frais d'inscription", "Statut", "Message"])
    for d in queryset.select_related("formation", "cohorte"):
        writer.writerow([
            d.cree_le.strftime("%d/%m/%Y %H:%M"), d.prenom, d.nom, d.telephone, d.email, d.formation,
            d.cohorte or "", d.get_profil_display(), d.get_modalite_display(), d.frais,
            d.get_statut_display(), d.message,
        ])
    return response


@admin.register(DemandeInscription)
class DemandeInscriptionAdmin(admin.ModelAdmin):
    list_display = ("cree_le", "prenom", "nom", "telephone", "formation", "profil", "modalite", "statut")
    list_display_links = ("prenom", "nom")
    list_editable = ("statut",)
    list_filter = ("statut", "cohorte", "formation__secteur", "formation", "modalite", "profil")
    search_fields = ("prenom", "nom", "telephone", "email")
    date_hierarchy = "cree_le"
    readonly_fields = ("cree_le", "frais")
    actions = [exporter_csv]

    @admin.display(description="frais d'inscription (FCFA)")
    def frais(self, obj):
        return f"{obj.frais:,}".replace(",", " ")


@admin.register(MessageContact)
class MessageContactAdmin(admin.ModelAdmin):
    list_display = ("cree_le", "nom", "sujet", "telephone", "email", "traite")
    list_editable = ("traite",)
    list_filter = ("traite",)
    search_fields = ("nom", "email", "sujet", "message")
    readonly_fields = ("cree_le",)
