from django.contrib import admin

from .models import Cohorte, Formation, Secteur


class FormationInline(admin.TabularInline):
    model = Formation
    fields = ("ordre", "titre", "prix_etudiant", "prix_professionnel", "est_nouveau", "est_active")
    extra = 0
    show_change_link = True


@admin.register(Secteur)
class SecteurAdmin(admin.ModelAdmin):
    list_display = ("nom", "ordre", "nb_formations")
    list_editable = ("ordre",)
    prepopulated_fields = {"slug": ("nom",)}
    inlines = [FormationInline]

    @admin.display(description="formations")
    def nb_formations(self, obj):
        return obj.formations.count()


@admin.register(Formation)
class FormationAdmin(admin.ModelAdmin):
    list_display = (
        "ordre", "titre", "secteur", "duree_semaines", "prix_etudiant", "prix_professionnel",
        "est_nouveau", "est_active",
    )
    list_display_links = ("titre",)
    list_editable = ("prix_etudiant", "prix_professionnel", "est_nouveau", "est_active")
    list_filter = ("secteur", "est_active", "est_nouveau")
    search_fields = ("titre", "objectif")
    prepopulated_fields = {"slug": ("titre",)}
    fieldsets = (
        (None, {"fields": ("secteur", "ordre", "titre", "slug", "image", "est_nouveau", "est_active")}),
        ("Contenu", {"fields": ("objectif", "public_cible")}),
        ("Durée", {"fields": ("duree_semaines", "seances_par_semaine", "volume_horaire")}),
        ("Tarifs (FCFA)", {"fields": ("prix_etudiant", "prix_professionnel", "tarif_mensuel")}),
    )


@admin.register(Cohorte)
class CohorteAdmin(admin.ModelAdmin):
    list_display = ("nom", "date_debut", "en_ligne", "presentiel", "inscriptions_ouvertes")
    list_editable = ("inscriptions_ouvertes",)
    filter_horizontal = ("formations",)
