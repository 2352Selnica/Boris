"""Validacija podatkov pred vnosom v evidenco."""

from datetime import date


def validate_device_data(data: dict) -> list[str]:
    """Preveri obvezna polja za pripomoček."""
    errors = []
    required = ["ident", "name", "manufacturer", "risk_class", "udi_di"]
    for field in required:
        if not data.get(field):
            errors.append(f"Polje '{field}' je obvezno.")
    if data.get("risk_class") not in {"I", "IIa", "IIb", "III"}:
        errors.append("Razred tveganja mora biti I, IIa, IIb ali III.")
    return errors


def validate_udi_record(data: dict) -> list[str]:
    """Preveri obvezna polja za UDI zapis."""
    errors = []
    required = ["udi_pi", "expiry_date", "delivery_date", "supplier", "location"]
    for field in required:
        if not data.get(field):
            errors.append(f"Polje '{field}' je obvezno.")
    expiry = data.get("expiry_date")
    if isinstance(expiry, date) and expiry < date.today():
        errors.append("Rok uporabe je že potekel.")
    return errors
