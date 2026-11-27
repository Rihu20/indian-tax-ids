import pytest

from indian_tax_ids import (
    detect_type,
    gstin_check_digit,
    is_valid,
    normalize,
    validate,
    validate_gstin,
    validate_ifsc,
    validate_pan,
    validate_pincode,
    validate_tan,
    validate_udyam,
)

VALID_GSTIN = "27AAPFU0939F1ZV"  # widely published sample GSTIN


# ------------------------------------------------------------------ GSTIN
def test_known_gstin_is_valid():
    r = validate_gstin(VALID_GSTIN)
    assert r.is_valid, r.errors
    assert r.details["state_code"] == "27"
    assert r.details["state_name"] == "Maharashtra"
    assert r.details["pan"] == "AAPFU0939F"
    assert r.details["pan_holder_type"].startswith("Firm")
    assert r.details["entity_number"] == "1"


def test_gstin_check_digit_function():
    assert gstin_check_digit(VALID_GSTIN[:14]) == "V"


@pytest.mark.parametrize("bad_last", list("0123456789ABCDEFGHIJKLMNOPQRSTUWXYZ"))
def test_every_wrong_check_digit_is_rejected(bad_last):
    r = validate_gstin(VALID_GSTIN[:14] + bad_last)
    assert not r.is_valid
    assert any("Check digit" in e for e in r.errors)


def test_gstin_normalizes_lowercase_and_spaces():
    assert validate_gstin("  27aapfu0939f1zv ").is_valid
    assert validate_gstin("27 AAPFU 0939F 1ZV").is_valid


def test_gstin_wrong_length():
    r = validate_gstin("27AAPFU0939F1Z")
    assert not r.is_valid and "15 characters" in r.errors[0]


def test_gstin_bad_format():
    r = validate_gstin("27AAPFU0939F1XV")  # 14th char must be Z
    assert not r.is_valid and "format" in r.errors[0]


def test_gstin_unknown_state_code():
    first14 = "50AAPFU0939F1Z"
    r = validate_gstin(first14 + gstin_check_digit(first14))
    assert not r.is_valid
    assert any("state code" in e for e in r.errors)


def test_gstin_embedded_pan_bad_holder_type():
    first14 = "27AAPXU0939F1Z"  # X is not a valid holder type
    r = validate_gstin(first14 + gstin_check_digit(first14))
    assert not r.is_valid
    assert any("Embedded PAN" in e for e in r.errors)


def test_gstin_empty_and_none():
    assert not validate_gstin("").is_valid
    assert not validate_gstin(None).is_valid


def test_check_digit_rejects_bad_input():
    with pytest.raises(ValueError):
        gstin_check_digit("SHORT")
    with pytest.raises(ValueError):
        gstin_check_digit("27AAPFU0939F1#")


def test_constructed_gstins_for_every_state_validate():
    for state in ["01", "07", "24", "29", "33", "36", "37", "38", "97", "99"]:
        first14 = f"{state}ABCPE1234F1Z"
        assert validate_gstin(first14 + gstin_check_digit(first14)).is_valid, state


# -------------------------------------------------------------------- PAN
@pytest.mark.parametrize(
    "pan,holder",
    [
        ("ABCPE1234F", "Individual"),
        ("AAACR5055K", "Company"),
        ("ABCHE1234F", "Hindu Undivided Family (HUF)"),
        ("ABCTE1234F", "Trust"),
        ("ABCGE1234F", "Government"),
    ],
)
def test_pan_holder_types(pan, holder):
    r = validate_pan(pan)
    assert r.is_valid
    assert r.details["holder_type"] == holder


def test_pan_invalid_holder_type():
    r = validate_pan("ABCXE1234F")
    assert not r.is_valid and "holder type" in r.errors[0]


@pytest.mark.parametrize("bad", ["ABCPE1234", "ABCPE12345", "1BCPE1234F", "ABCPE12X4F", "ABCPE1234"])
def test_pan_bad_formats(bad):
    assert not validate_pan(bad).is_valid


def test_pan_bool():
    assert bool(validate_pan("ABCPE1234F")) is True
    assert bool(validate_pan("bad")) is False


# -------------------------------------------------------------------- TAN
def test_tan_valid():
    r = validate_tan("MUMA12345B")
    assert r.is_valid
    assert r.details["city_code"] == "MUM"


@pytest.mark.parametrize("bad", ["MUM12345B", "MUMA1234BB", "MUMA123456"])
def test_tan_invalid(bad):
    assert not validate_tan(bad).is_valid


# ------------------------------------------------------------------ UDYAM
def test_udyam_valid():
    r = validate_udyam("udyam-mh-26-0012345")
    assert r.is_valid
    assert r.details["state_name"] == "Maharashtra"
    assert r.details["district_code"] == "26"


@pytest.mark.parametrize("bad", ["UDYAM-MH-26-001234", "UDYOG-MH-26-0012345", "UDYAM-M1-26-0012345"])
def test_udyam_invalid(bad):
    assert not validate_udyam(bad).is_valid


# ------------------------------------------------------------------- IFSC
def test_ifsc_valid():
    r = validate_ifsc("SBIN0001234")
    assert r.is_valid
    assert r.details == {"bank_code": "SBIN", "branch_code": "001234"}


def test_ifsc_fifth_char_must_be_zero():
    r = validate_ifsc("SBIN1001234")
    assert not r.is_valid and "5th character" in r.errors[0]


def test_ifsc_wrong_length():
    assert "11 characters" in validate_ifsc("SBIN000123").errors[0]


# ---------------------------------------------------------------- PINCODE
def test_pincode_valid_and_region():
    r = validate_pincode("400001")
    assert r.is_valid
    assert "Maharashtra" in r.details["region"]


def test_pincode_from_excel_float_and_int():
    assert validate_pincode(110001).is_valid
    assert validate_pincode("110001.0").is_valid


@pytest.mark.parametrize("bad", ["012345", "12345", "1234567", "11000A"])
def test_pincode_invalid(bad):
    assert not validate_pincode(bad).is_valid


# ------------------------------------------------------ detect / generic
@pytest.mark.parametrize(
    "value,kind",
    [
        (VALID_GSTIN, "GSTIN"),
        ("ABCPE1234F", "PAN"),
        ("MUMA12345B", "TAN"),
        ("UDYAM-MH-26-0012345", "UDYAM"),
        ("SBIN0001234", "IFSC"),
        ("400001", "PINCODE"),
        ("hello", None),
    ],
)
def test_detect_type(value, kind):
    assert detect_type(value) == kind


def test_validate_auto_and_forced():
    assert validate(VALID_GSTIN).id_type == "GSTIN"
    assert validate("abcpe1234f", "pan").is_valid
    assert not validate("nonsense").is_valid
    assert "Unknown id type" in validate("x", "aadhaar").errors[0]


def test_is_valid_and_normalize():
    assert is_valid("SBIN0001234")
    assert normalize(None) == ""
    assert normalize(" ab cd ") == "ABCD"


def test_to_dict():
    d = validate_pan("ABCPE1234F").to_dict()
    assert d["is_valid"] is True and d["id_type"] == "PAN"
