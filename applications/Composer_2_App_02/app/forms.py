"""
Formulaires WTForms — validation côté serveur.
"""
from datetime import datetime

from flask_wtf import FlaskForm
from wtforms import BooleanField, HiddenField, IntegerField, PasswordField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, NumberRange, Optional, ValidationError


class LoginForm(FlaskForm):
    username = StringField("Nom d'utilisateur", validators=[DataRequired(), Length(min=2, max=80)])
    password = PasswordField("Mot de passe", validators=[DataRequired(), Length(min=4, max=128)])
    submit = SubmitField("Connexion")


class RegisterForm(FlaskForm):
    username = StringField("Nom d'utilisateur", validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField("Courriel", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField("Mot de passe", validators=[DataRequired(), Length(min=6, max=128)])
    password_confirm = PasswordField("Confirmation", validators=[DataRequired(), Length(min=6, max=128)])
    submit = SubmitField("Créer un compte")

    def validate_password_confirm(self, field):
        if field.data != self.password.data:
            raise ValidationError("Les mots de passe ne correspondent pas.")


class RoomSearchForm(FlaskForm):
    q = StringField("Recherche (nom)", validators=[Optional(), Length(max=120)])
    min_capacity = IntegerField("Capacité minimale", validators=[Optional(), NumberRange(min=1, max=500)])
    equipment = StringField("Équipements (ex: vidéo, tableau)", validators=[Optional(), Length(max=200)])
    submit = SubmitField("Filtrer")


class BookingForm(FlaskForm):
    room_id = SelectField("Salle", coerce=int, validators=[DataRequired()])
    title = StringField("Titre", validators=[DataRequired(), Length(min=2, max=200)])
    start_at = StringField("Début (AAAA-MM-JJ HH:MM)", validators=[DataRequired(), Length(max=32)])
    end_at = StringField("Fin (AAAA-MM-JJ HH:MM)", validators=[DataRequired(), Length(max=32)])
    submit = SubmitField("Réserver")

    def validate_start_at(self, field):
        self._parsed_start = self._parse_dt(field.data, "Début")

    def validate_end_at(self, field):
        self._parsed_end = self._parse_dt(field.data, "Fin")
        if hasattr(self, "_parsed_start") and hasattr(self, "_parsed_end"):
            if self._parsed_end <= self._parsed_start:
                raise ValidationError("La fin doit être postérieure au début.")

    @staticmethod
    def _parse_dt(value: str, label: str) -> datetime:
        value = (value or "").strip()
        for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M"):
            try:
                return datetime.strptime(value, fmt)
            except ValueError:
                continue
        raise ValidationError(f"{label} : format invalide (utilisez AAAA-MM-JJ HH:MM).")


class BookingEditForm(FlaskForm):
    booking_id = HiddenField(validators=[DataRequired()])
    title = StringField("Titre", validators=[DataRequired(), Length(min=2, max=200)])
    start_at = StringField("Début", validators=[DataRequired(), Length(max=32)])
    end_at = StringField("Fin", validators=[DataRequired(), Length(max=32)])
    submit = SubmitField("Enregistrer les modifications")

    def validate_start_at(self, field):
        self._parsed_start = BookingForm._parse_dt(field.data, "Début")

    def validate_end_at(self, field):
        self._parsed_end = BookingForm._parse_dt(field.data, "Fin")
        if hasattr(self, "_parsed_start") and hasattr(self, "_parsed_end"):
            if self._parsed_end <= self._parsed_start:
                raise ValidationError("La fin doit être postérieure au début.")


class AdminRoomForm(FlaskForm):
    name = StringField("Nom", validators=[DataRequired(), Length(min=2, max=120)])
    capacity = IntegerField("Capacité", validators=[DataRequired(), NumberRange(min=1, max=500)])
    equipment_csv = StringField("Équipements (séparés par des virgules)", validators=[Optional(), Length(max=500)])
    description = TextAreaField("Description", validators=[Optional(), Length(max=2000)])
    is_active = BooleanField("Active", default=True)
    submit = SubmitField("Enregistrer")
