"""Razčlenjevalnik UDI (Unique Device Identifier) kode."""

import re
from datetime import datetime


class UDIParseError(ValueError):
    """Napaka pri razčlenjevanju UDI kode."""


def parse_udi(raw_udi: str) -> dict:
    """Razčleni UDI kodo v UDI-DI in UDI-PI komponente."""
    if not raw_udi or not isinstance(raw_udi, str):
        raise UDIParseError("UDI koda je prazna ali neveljavna.")

    raw_udi = raw_udi.strip()

    di_match = re.search(r"\(01\)(\d{14})", raw_udi)
    if not di_match:
        raise UDIParseError("Manjka UDI-DI (01) v kodi.")

    result = {
        "udi_di": di_match.group(1),
        "udi_pi": raw_udi,
        "lot": None,
        "serial_number": None,
        "expiry_date": None,
        "production_date": None,
    }

    lot_match = re.search(r"\(10\)([^\(]+)", raw_udi)
    if lot_match:
        result["lot"] = lot_match.group(1).strip()

    sn_match = re.search(r"\(21\)([^\(]+)", raw_udi)
    if sn_match:
        result["serial_number"] = sn_match.group(1).strip()

    exp_match = re.search(r"\(17\)(\d{6})", raw_udi)
    if exp_match:
        result["expiry_date"] = _parse_gs1_date(exp_match.group(1))

    prod_match = re.search(r"\(11\)(\d{6})", raw_udi)
    if prod_match:
        result["production_date"] = _parse_gs1_date(prod_match.group(1))

    return result


def _parse_gs1_date(yymmdd: str):
    yy = int(yymmdd[0:2])
    mm = int(yymmdd[2:4])
    dd = int(yymmdd[4:6])
    year = 1900 + yy if yy >= 50 else 2000 + yy
    try:
        return datetime(year, mm, dd).date()
    except ValueError as exc:
        raise UDIParseError(f"Neveljaven datum v UDI: {yymmdd}") from exc
