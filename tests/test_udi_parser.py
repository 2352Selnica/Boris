import pytest
from datetime import date
from app.services.udi_parser import parse_udi, UDIParseError


def test_parse_capsocam_udi():
    raw = "(01)00867770000261(17)280203(10)01-26-0012(21)A320WF.831"
    result = parse_udi(raw)
    assert result["udi_di"] == "00867770000261"
    assert result["lot"] == "01-26-0012"
    assert result["serial_number"] == "A320WF.831"
    assert result["expiry_date"] == date(2028, 2, 3)


def test_parse_invalid_udi():
    with pytest.raises(UDIParseError):
        parse_udi("invalid")
