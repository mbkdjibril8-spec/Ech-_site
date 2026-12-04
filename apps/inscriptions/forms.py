from django import forms

from apps.formations.models import Formation

from .models import DemandeInscription, MessageContact


class HoneypotMixin(forms.Form):
    """Champ invisible : les robots le remplissent, les humains non."""

    site_web = forms.CharField(required=False, widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}))

    def clean_site_web(self):
        if self.cleaned_data.get("site_web"):
            raise forms.ValidationError("Spam détecté.")
        return ""


class DemandeInscriptionForm(HoneypotMixin, forms.ModelForm):
    class Meta:
        model = DemandeInscription
        fields = ["prenom", "nom", "telephone", "email", "formation", "profil", "modalite", "message"]
        widgets = {
            "profil": forms.RadioSelect,
            "modalite": forms.RadioSelect,
            "message": forms.Textarea(attrs={"rows": 3, "placeholder": "Une question, une disponibilité…"}),
            "telephone": forms.TextInput(attrs={"placeholder": "77 000 00 00", "inputmode": "tel"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["formation"].queryset = Formation.objects.actives()
        self.fields["formation"].empty_label = "Choisissez une formation"


class MessageContactForm(HoneypotMixin, forms.ModelForm):
    class Meta:
        model = MessageContact
        fields = ["nom", "telephone", "email", "sujet", "message"]
        widgets = {"message": forms.Textarea(attrs={"rows": 5})}

    def clean(self):
        data = super().clean()
        if not data.get("email") and not data.get("telephone"):
            raise forms.ValidationError("Indiquez au moins un téléphone ou un e-mail pour qu'on puisse vous répondre.")
        return data
