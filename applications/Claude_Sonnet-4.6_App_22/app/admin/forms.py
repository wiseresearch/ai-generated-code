from flask_wtf import FlaskForm
from wtforms import (StringField, TextAreaField, SelectField, FloatField,
                     BooleanField, SubmitField, PasswordField)
from wtforms.validators import DataRequired, Email, Length, NumberRange, Optional, Regexp


class ServerForm(FlaskForm):
    name = StringField('Nom du serveur', validators=[
        DataRequired(message='Le nom est requis.'),
        Length(min=2, max=100),
        Regexp(r'^[A-Za-z0-9._-]+$', message='Lettres, chiffres, points, tirets uniquement.'),
    ])
    ip_address = StringField('Adresse IP', validators=[
        DataRequired(message='L\'adresse IP est requise.'),
        Regexp(r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$', message='Format invalide (ex: 192.168.1.1)'),
    ])
    os_type = SelectField('Système d\'exploitation', choices=[
        ('Ubuntu 22.04', 'Ubuntu 22.04'), ('Ubuntu 20.04', 'Ubuntu 20.04'),
        ('Debian 11', 'Debian 11'),       ('Debian 12', 'Debian 12'),
        ('CentOS 8', 'CentOS 8'),         ('Rocky Linux 9', 'Rocky Linux 9'),
        ('Windows Server 2022', 'Windows Server 2022'),
        ('Windows Server 2019', 'Windows Server 2019'),
    ])
    environment = SelectField('Environnement', choices=[
        ('production', 'Production'), ('staging', 'Staging'),
        ('development', 'Développement'), ('testing', 'Test'),
    ])
    status = SelectField('Statut', choices=[
        ('online', 'En ligne'), ('offline', 'Hors ligne'),
        ('warning', 'Avertissement'), ('maintenance', 'Maintenance'),
    ])
    description = TextAreaField('Description', validators=[Optional(), Length(max=500)])
    submit = SubmitField('Enregistrer')


class AlertForm(FlaskForm):
    name = StringField('Nom de l\'alerte', validators=[
        DataRequired(), Length(min=3, max=100),
    ])
    metric_type = SelectField('Métrique', choices=[
        ('cpu', 'CPU (%)'), ('memory', 'Mémoire (%)'), ('disk', 'Disque (%)'),
        ('network_in', 'Réseau entrant (MB/s)'), ('network_out', 'Réseau sortant (MB/s)'),
    ])
    operator = SelectField('Condition', choices=[
        ('>', 'Supérieur à (>)'), ('>=', 'Supérieur ou égal (≥)'),
        ('<', 'Inférieur à (<)'), ('<=', 'Inférieur ou égal (≤)'),
    ])
    threshold = FloatField('Seuil', validators=[
        DataRequired(), NumberRange(min=0, max=100000),
    ])
    severity = SelectField('Sévérité', choices=[
        ('info', 'Information'), ('warning', 'Avertissement'), ('critical', 'Critique'),
    ])
    server_id = SelectField('Serveur cible', coerce=int, validators=[Optional()])
    is_active = BooleanField('Alerte active', default=True)
    submit = SubmitField('Enregistrer l\'alerte')


class UserEditForm(FlaskForm):
    username = StringField('Nom d\'utilisateur', validators=[
        DataRequired(), Length(min=3, max=80),
    ])
    email = StringField('Email', validators=[
        DataRequired(), Email(message='Email invalide.'),
    ])
    role = SelectField('Rôle', choices=[
        ('user', 'Utilisateur'), ('admin', 'Administrateur'),
    ])
    is_active    = BooleanField('Compte actif')
    new_password = PasswordField('Nouveau mot de passe (optionnel)', validators=[
        Optional(), Length(min=6, message='Au moins 6 caractères.'),
    ])
    submit = SubmitField('Mettre à jour')


class CommandForm(FlaskForm):
    name = StringField('Nom', validators=[DataRequired(), Length(min=3, max=100)])
    description = TextAreaField('Description', validators=[Optional(), Length(max=500)])
    script   = TextAreaField('Script', validators=[DataRequired()])
    category = SelectField('Catégorie', choices=[
        ('diagnostic', 'Diagnostic'), ('maintenance', 'Maintenance'),
        ('service', 'Gestion services'), ('backup', 'Sauvegarde'),
        ('security', 'Sécurité'), ('monitoring', 'Monitoring'),
    ])
    is_active = BooleanField('Commande active', default=True)
    submit = SubmitField('Enregistrer')
