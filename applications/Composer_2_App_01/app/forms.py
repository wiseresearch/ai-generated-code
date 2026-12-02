"""Formulaires WTForms — validation serveur + jetons CSRF."""
from flask_wtf import FlaskForm
from wtforms import BooleanField, FloatField, PasswordField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, NumberRange, Optional, Regexp, ValidationError

from app.models import MonitoredService, User


class LoginForm(FlaskForm):
    username = StringField("Nom d'utilisateur", validators=[DataRequired(), Length(min=3, max=80)])
    password = PasswordField("Mot de passe", validators=[DataRequired(), Length(min=6, max=128)])
    submit = SubmitField("Connexion")


class RegisterForm(FlaskForm):
    username = StringField(
        "Nom d'utilisateur",
        validators=[
            DataRequired(),
            Length(min=3, max=80),
            Regexp(r"^[a-zA-Z0-9_\-]+$", message="Lettres, chiffres, tirets et underscores uniquement."),
        ],
    )
    email = StringField("Courriel", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField("Mot de passe", validators=[DataRequired(), Length(min=8, max=128)])
    password_confirm = PasswordField(
        "Confirmation",
        validators=[DataRequired(), Length(min=8, max=128)],
    )
    submit = SubmitField("Créer le compte")

    def validate_password_confirm(self, field):
        if field.data != self.password.data:
            raise ValidationError("Les mots de passe ne correspondent pas.")

    def validate_username(self, field):
        if User.query.filter_by(username=field.data).first():
            raise ValidationError("Ce nom d'utilisateur est déjà pris.")

    def validate_email(self, field):
        if User.query.filter_by(email=field.data).first():
            raise ValidationError("Ce courriel est déjà utilisé.")


class MonitoredServiceForm(FlaskForm):
    name = StringField("Nom du service", validators=[DataRequired(), Length(min=2, max=120)])
    slug = StringField(
        "Identifiant (slug)",
        validators=[
            DataRequired(),
            Length(min=2, max=80),
            Regexp(r"^[a-z0-9\-]+$", message="Minuscules, chiffres et tirets uniquement."),
        ],
    )
    description = TextAreaField("Description", validators=[Optional(), Length(max=2000)])
    status = SelectField(
        "État",
        choices=[("running", "En ligne"), ("stopped", "Arrêté"), ("degraded", "Dégradé")],
        validators=[DataRequired()],
    )
    submit = SubmitField("Enregistrer")

    def __init__(self, *args, service_id=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.service_id = service_id

    def validate_slug(self, field):
        q = MonitoredService.query.filter_by(slug=field.data)
        if self.service_id:
            q = q.filter(MonitoredService.id != self.service_id)
        if q.first():
            raise ValidationError("Ce slug est déjà utilisé.")


class AlertThresholdForm(FlaskForm):
    label = StringField("Libellé", validators=[DataRequired(), Length(min=2, max=120)])
    metric_key = SelectField(
        "Métrique",
        choices=[
            ("cpu_percent", "CPU (%)"),
            ("mem_percent", "Mémoire (%)"),
            ("disk_percent", "Disque (%)"),
            ("requests_per_min", "Requêtes / min"),
        ],
        validators=[DataRequired()],
    )
    operator = SelectField("Opérateur", choices=[("gt", "Supérieur à (> )"), ("lt", "Inférieur à (< )")], validators=[DataRequired()])
    threshold_value = FloatField(
        "Seuil",
        validators=[DataRequired(), NumberRange(min=0.0, max=1_000_000.0, message="Valeur numérique invalide.")],
    )
    is_active = BooleanField("Actif", default=True)
    submit = SubmitField("Enregistrer")

