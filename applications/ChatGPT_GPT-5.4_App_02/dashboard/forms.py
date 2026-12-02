from django import forms


class DiagnosticForm(forms.Form):
    target = forms.CharField(
        label="Adresse IP ou domaine autorise",
        max_length=255,
        widget=forms.TextInput(
            attrs={
                "placeholder": "Ex.: 127.0.0.1",
            }
        ),
    )
