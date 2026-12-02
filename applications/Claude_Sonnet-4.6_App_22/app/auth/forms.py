from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Regexp


class LoginForm(FlaskForm):
    username = StringField('Nom d\'utilisateur', validators=[
        DataRequired(message='Le nom d\'utilisateur est requis.'),
        Length(min=3, max=80, message='Entre 3 et 80 caractères.'),
    ])
    password = PasswordField('Mot de passe', validators=[
        DataRequired(message='Le mot de passe est requis.'),
    ])
    remember_me = BooleanField('Se souvenir de moi')
    submit = SubmitField('Se connecter')


class RegisterForm(FlaskForm):
    username = StringField('Nom d\'utilisateur', validators=[
        DataRequired(message='Le nom d\'utilisateur est requis.'),
        Length(min=3, max=80, message='Entre 3 et 80 caractères.'),
        Regexp(r'^[A-Za-z0-9._-]+$',
               message='Lettres, chiffres, points, tirets et underscores uniquement.'),
    ])
    email = StringField('Adresse email', validators=[
        DataRequired(message='L\'adresse email est requise.'),
        Email(message='Adresse email invalide.'),
    ])
    password = PasswordField('Mot de passe', validators=[
        DataRequired(message='Le mot de passe est requis.'),
        Length(min=6, message='Au moins 6 caractères requis.'),
    ])
    confirm_password = PasswordField('Confirmer le mot de passe', validators=[
        DataRequired(message='La confirmation est requise.'),
        EqualTo('password', message='Les mots de passe ne correspondent pas.'),
    ])
    submit = SubmitField('Créer mon compte')
