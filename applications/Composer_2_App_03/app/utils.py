"""Utilitaires : validation carte (simulation), helpers."""
import re
from datetime import datetime


def luhn_valid(card_number: str) -> bool:
    """Algorithme de Luhn pour numéro de carte."""
    digits = [int(c) for c in card_number if c.isdigit()]
    if len(digits) < 13 or len(digits) > 19:
        return False
    checksum = 0
    parity = len(digits) % 2
    for i, d in enumerate(digits):
        if i % 2 == parity:
            d *= 2
            if d > 9:
                d -= 9
        checksum += d
    return checksum % 10 == 0


def validate_card_fields(
    card_number: str,
    card_name: str,
    expiry: str,
    cvv: str,
) -> tuple[bool, str]:
    """
    Validation serveur du formulaire de paiement (simulation).
    Retourne (ok, message_erreur).
    """
    number = re.sub(r"\D", "", card_number or "")
    if not number:
        return False, "Le numéro de carte est obligatoire."
    if not luhn_valid(number):
        return False, "Numéro de carte invalide (contrôle Luhn)."
    name = (card_name or "").strip()
    if len(name) < 3:
        return False, "Le nom sur la carte doit contenir au moins 3 caractères."
    if not re.match(r"^[A-Za-zÀ-ÿ\s'\-]+$", name):
        return False, "Le nom sur la carte contient des caractères non autorisés."

    exp = (expiry or "").strip().replace(" ", "")
    m = re.match(r"^(0[1-9]|1[0-2])\/(\d{2})$", exp)
    if not m:
        return False, "Date d'expiration invalide (format MM/AA requis)."
    month, year_short = int(m.group(1)), int(m.group(2))
    year = 2000 + year_short
    now = datetime.utcnow()
    # Carte valide jusqu'à la fin du mois d'expiration
    if (year, month) < (now.year, now.month):
        return False, "La carte est expirée."

    cvv_clean = re.sub(r"\D", "", cvv or "")
    if len(cvv_clean) not in (3, 4):
        return False, "Le CVV doit comporter 3 ou 4 chiffres."

    return True, ""


def card_last_four(card_number: str) -> str:
    digits = re.sub(r"\D", "", card_number or "")
    return digits[-4:] if len(digits) >= 4 else ""
