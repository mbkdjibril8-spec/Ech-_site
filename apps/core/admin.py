from django.contrib import admin

from .models import Fondateur, InformationsSite, Service, Temoignage

admin.site.site_header = "Echelonne Sénégal — Administration"
admin.site.site_title = "Echelonne Sénégal"
admin.site.index_title = "Gestion du site"


@admin.register(InformationsSite)
class InformationsSiteAdmin(admin.ModelAdmin):
    fieldsets = (
        (None, {"fields": ("nom", "slogan", "adresse")}),
        ("Contact", {"fields": ("telephone_principal", "telephone_secondaire", "whatsapp", "email")}),
        ("Réseaux sociaux", {"fields": ("facebook", "instagram", "linkedin", "tiktok")}),
    )

    def has_add_permission(self, request):
        return not InformationsSite.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("titre", "ordre", "est_actif")
    list_editable = ("ordre", "est_actif")


@admin.register(Temoignage)
class TemoignageAdmin(admin.ModelAdmin):
    list_display = ("auteur", "fonction", "est_publie", "ordre")
    list_editable = ("est_publie", "ordre")


@admin.register(Fondateur)
class FondateurAdmin(admin.ModelAdmin):
    list_display = ("nom", "role", "ordre", "est_visible")
    list_editable = ("ordre", "est_visible")
