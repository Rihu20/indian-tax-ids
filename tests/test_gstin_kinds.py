import pytest

from indian_tax_ids import GSTIN_KINDS, gstin_check_digit, gstin_kind, validate_gstin
from indian_tax_ids.cli import main


def make(first14: str) -> str:
    """Append the correct check digit (sample numbers are synthetic)."""
    return first14 + gstin_check_digit(first14)


SAMPLES = {
    "regular": make("27AAPFU0939F1Z"),
    "tds": make("07DELA12345B1D"),
    "tcs": make("29AABCF8078M1C"),
    "uin": make("0717UNO00157UN"),
    "nrtp": make("0525USA12345NR"),
    "oidar": make("9917USA29001OS"),
}


@pytest.mark.parametrize("kind", GSTIN_KINDS)
def test_every_kind_validates_and_reports_kind(kind):
    r = validate_gstin(SAMPLES[kind])
    assert r.is_valid, r.errors
    assert r.details["kind"] == kind and r.details["kind_name"]
    assert gstin_kind(SAMPLES[kind]) == kind


@pytest.mark.parametrize("kind", GSTIN_KINDS)
def test_check_digit_enforced_for_every_kind(kind):
    good = SAMPLES[kind]
    bad = good[:14] + ("0" if good[14] != "0" else "1")
    r = validate_gstin(bad)
    assert not r.is_valid and any("Check digit" in e for e in r.errors)


def test_regular_still_has_pan_details():
    d = validate_gstin(SAMPLES["regular"]).details
    assert d["pan"] == "AAPFU0939F" and d["entity_number"] == "1" and d["state_name"] == "Maharashtra"


def test_tds_details_and_embedded_tan():
    d = validate_gstin(SAMPLES["tds"]).details
    assert d["tan"] == "DELA12345B" and d["state_name"] == "Delhi" and "pan" not in d


def test_tcs_details():
    d = validate_gstin(SAMPLES["tcs"]).details
    assert d["pan"] == "AABCF8078M" and d["pan_holder_type"] == "Company"


def test_tcs_with_bad_embedded_pan():
    r = validate_gstin(make("29AABXF8078M1C"))
    assert not r.is_valid and any("Embedded PAN" in e for e in r.errors)


@pytest.mark.parametrize("kind", ["uin", "nrtp", "oidar"])
def test_foreign_kinds_details(kind):
    d = validate_gstin(SAMPLES[kind]).details
    assert len(d["year"]) == 2 and len(d["country_code"]) == 3 and len(d["serial"]) == 5
    assert "pan" not in d


def test_oidar_must_use_state_99():
    r = validate_gstin(make("0717USA29001OS"))
    assert not r.is_valid and any("99" in e for e in r.errors)


def test_unknown_state_for_special_kind():
    r = validate_gstin(make("50DELA12345B1D"))
    assert not r.is_valid and any("state code" in e for e in r.errors)


@pytest.mark.parametrize("bad", ["07DELA12345B1X5", "0717UNO0015AUN5", "27AAPFU0939F1XV"])
def test_unknown_shapes(bad):
    assert gstin_kind(bad) is None
    assert "format is invalid" in validate_gstin(bad).errors[0]


def test_cli_prints_kind(capsys):
    assert main(["check", SAMPLES["tds"]]) == 0
    assert "kind: tds" in capsys.readouterr().out
