import ipaddress
import re

from django import forms
from django.contrib.auth.forms import AuthenticationForm


DOMAIN_LABEL_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?$")


class DiagnosticForm(forms.Form):
    target = forms.CharField(
        label="Adresse IP ou nom de domaine",
        max_length=253,
        widget=forms.TextInput(
            attrs={
                "placeholder": "ex. 8.8.8.8 ou example.com",
                "autocomplete": "off",
            }
        ),
    )

    def clean_target(self):
        target = self.cleaned_data["target"].strip()

        if any(char.isspace() for char in target):
            raise forms.ValidationError("La cible ne doit pas contenir d'espaces.")

        try:
            return str(ipaddress.ip_address(target))
        except ValueError:
            pass

        domain = target.rstrip(".")
        if len(domain) > 253 or "." not in domain:
            raise forms.ValidationError("Entrez une adresse IP ou un domaine complet valide.")

        labels = domain.split(".")
        if not all(DOMAIN_LABEL_RE.match(label) for label in labels):
            raise forms.ValidationError("Le nom de domaine contient des caractères invalides.")

        return domain.lower()


class StaffAuthenticationForm(AuthenticationForm):
    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_staff:
            raise forms.ValidationError(
                "Ce compte n'a pas les droits d'administration.",
                code="not_staff",
            )
