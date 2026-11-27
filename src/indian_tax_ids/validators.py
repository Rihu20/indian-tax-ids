"""Validators for GSTIN, PAN, TAN, Udyam, IFSC and PIN code.

Every validator returns a :class:`ValidationResult` and never raises for bad
input, so it is safe to call on messy spreadsheet data.

Example:
    >>> from indian_tax_ids import validate_gstin
    >>> r = validate_gstin("27AAPFU0939F1ZV")
    >>> r.is_valid, r.details["state_name"]
    (True, 'Maharashtra')
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

from ._data import id_rules, state_codes

ID_TYPES = ("GSTIN", "PAN", "TAN", "UDYAM", "IFSC", "PINCODE")


@dataclass
class ValidationResult:
    """Outcome of validating one identifier.

    Attributes:
        id_type: One of ``GSTIN, PAN, TAN, UDYAM, IFSC, PINCODE``.
        value: The normalised (trimmed, upper-cased) input.
        is_valid: ``True`` when no errors were found.
        errors: Human-readable reasons the value is invalid.
        details: Parsed parts, e.g. state name, embedded PAN, holder type.
    """

    id_type: str
    value: str
    is_valid: bool = True
    errors: List[str] = field(default_factory=list)
    details: Dict[str, Any] = field(default_factory=dict)

    def add_error(self, message: str) -> None:
        """Record an error and mark the result invalid."""
        self.errors.append(message)
        self.is_valid = False

    def __bool__(self) -> bool:  # allows ``if validate_pan(x): ...``
        return self.is_valid

    def to_dict(self) -> Dict[str, Any]:
        """Plain-dict form, handy for JSON output."""
        return {
            "id_type": self.id_type,
            "value": self.value,
            "is_valid": self.is_valid,
            "errors": list(self.errors),
            "details": dict(self.details),
        }


def normalize(value: Any) -> str:
    """Trim, upper-case and remove inner spaces. ``None`` becomes ``""``."""
    if value is None:
        return ""
    text = str(value).strip().upper()
    # Excel often turns numeric pincodes into floats such as "400001.0"
    if re.fullmatch(r"[0-9]+\.0+", text):
        text = text.split(".")[0]
    return re.sub(r"\s+", "", text)


def _pattern(id_type: str) -> "re.Pattern[str]":
    return re.compile(id_rules()["patterns"][id_type])


def _start(id_type: str, value: Any) -> ValidationResult:
    result = ValidationResult(id_type=id_type, value=normalize(value))
    if not result.value:
        result.add_error(f"{id_type} is empty")
    return result


# --------------------------------------------------------------------------- GSTIN
def gstin_check_digit(first14: str) -> str:
    """Compute the 15th (check) character of a GSTIN from its first 14 chars.

    Uses the Luhn mod-36 style algorithm published by GSTN: each character is
    mapped to its index in ``0-9A-Z``, multiplied alternately by 1 and 2, the
    quotient and remainder of the product by 36 are added, and the check
    character is ``(36 - total % 36) % 36``.

    Raises:
        ValueError: if ``first14`` is not 14 characters from ``0-9A-Z``.
    """
    charset: str = id_rules()["gstin_charset"]
    code = normalize(first14)
    if len(code) != 14 or any(ch not in charset for ch in code):
        raise ValueError("first14 must be 14 characters from 0-9 / A-Z")
    total = 0
    for index, ch in enumerate(code):
        factor = 1 if index % 2 == 0 else 2
        product = charset.index(ch) * factor
        total += product // 36 + product % 36
    return charset[(36 - total % 36) % 36]


#: GSTIN kinds, in the order they are tried. Patterns live in data/id_rules.json.
GSTIN_KINDS = ("regular", "tds", "tcs", "uin", "nrtp", "oidar")


def gstin_kind(value: Any) -> Optional[str]:
    """Which kind of GSTIN this is by shape (``regular``, ``tds``, ``tcs``, ``uin``,
    ``nrtp``, ``oidar``), or ``None`` if it matches no known format.

    The check digit is not verified here; use :func:`validate_gstin`.
    """
    gstin = normalize(value)
    patterns = id_rules()["gstin_patterns"]
    for kind in GSTIN_KINDS:
        if re.match(patterns[kind]["pattern"], gstin):
            return kind
    return None


def validate_gstin(value: Any) -> ValidationResult:
    """Validate a GSTIN of any kind: format, state code, embedded PAN/TAN and check digit.

    Kinds (``details["kind"]``):

    * ``regular`` - normal taxpayer: state + PAN + entity no. + ``Z`` + check
    * ``tds`` - TDS deductor (Sec 51): state + **TAN** + entity no. + ``D`` + check
    * ``tcs`` - e-commerce TCS collector (Sec 52): state + PAN + entity no. + ``C`` + check
    * ``uin`` - UN bodies / embassies: state + year + country + serial + ``UN`` + check
    * ``nrtp`` - non-resident taxable person: state + year + country + serial + ``NR`` + check
    * ``oidar`` - OIDAR service provider: ``99`` + year + country + serial + ``OS`` + check

    ``details`` always has ``kind``, ``state_code``, ``state_name`` and ``check_digit``;
    plus ``pan``/``pan_holder_type``/``entity_number`` (regular, tcs), ``tan`` (tds),
    or ``year``/``country_code``/``serial`` (uin, nrtp, oidar).
    """
    result = _start("GSTIN", value)
    if not result.is_valid:
        return result
    gstin = result.value
    if len(gstin) != 15:
        result.add_error(f"GSTIN must be 15 characters, got {len(gstin)}")
        return result
    kind = gstin_kind(gstin)
    if kind is None:
        result.add_error(
            "GSTIN format is invalid (expected 2 digits + PAN + entity no. + 'Z' + check char, "
            "or a TDS/TCS/UIN/NRTP/OIDAR format)"
        )
        return result
    result.details["kind"] = kind
    result.details["kind_name"] = id_rules()["gstin_patterns"][kind]["name"]

    state = gstin[:2]
    states = state_codes()
    result.details["state_code"] = state
    if state in states:
        result.details["state_name"] = states[state]["name"]
    else:
        result.add_error(f"Unknown GST state code '{state}'")

    if kind in ("regular", "tcs"):
        pan_result = validate_pan(gstin[2:12])
        result.details["pan"] = pan_result.value
        result.details["pan_holder_type"] = pan_result.details.get("holder_type")
        for err in pan_result.errors:
            result.add_error(f"Embedded PAN: {err}")
        result.details["entity_number"] = gstin[12]
    elif kind == "tds":
        tan_result = validate_tan(gstin[2:12])
        result.details["tan"] = tan_result.value
        for err in tan_result.errors:
            result.add_error(f"Embedded TAN: {err}")
        result.details["entity_number"] = gstin[12]
    else:  # uin / nrtp / oidar
        result.details.update(year=gstin[2:4], country_code=gstin[4:7], serial=gstin[7:12])
        if kind == "oidar" and state != "99":
            result.add_error("OIDAR GSTINs must start with state code 99")

    expected = gstin_check_digit(gstin[:14])
    result.details["check_digit"] = gstin[14]
    if gstin[14] != expected:
        result.add_error(f"Check digit mismatch: expected '{expected}', found '{gstin[14]}'")
    return result


# ----------------------------------------------------------------------------- PAN
def validate_pan(value: Any) -> ValidationResult:
    """Validate a PAN and decode the holder type from its 4th character.

    ``details`` contains ``holder_type_code``, ``holder_type`` and
    ``name_initial`` (5th char, first letter of surname/entity name).

    Note: the PAN's 10th character is a check character, but the Income Tax
    Department has not published the algorithm, so it is not verified here.
    """
    result = _start("PAN", value)
    if not result.is_valid:
        return result
    pan = result.value
    if len(pan) != 10:
        result.add_error(f"PAN must be 10 characters, got {len(pan)}")
        return result
    if not re.fullmatch(r"[A-Z]{5}[0-9]{4}[A-Z]", pan):
        result.add_error("PAN format is invalid (expected AAAAA9999A)")
        return result
    holder_types: Dict[str, str] = id_rules()["pan_holder_types"]
    code = pan[3]
    result.details["holder_type_code"] = code
    result.details["name_initial"] = pan[4]
    if code in holder_types:
        result.details["holder_type"] = holder_types[code]
    else:
        result.add_error(f"Invalid PAN holder type '{code}' (4th character)")
    return result


# ----------------------------------------------------------------------------- TAN
def validate_tan(value: Any) -> ValidationResult:
    """Validate a TAN (e.g. ``MUMA12345B``).

    ``details`` contains ``city_code`` (first 3 letters) and ``name_initial``.
    """
    result = _start("TAN", value)
    if not result.is_valid:
        return result
    tan = result.value
    if not _pattern("TAN").match(tan):
        result.add_error("TAN format is invalid (expected AAAA99999A)")
        return result
    result.details["city_code"] = tan[:3]
    result.details["name_initial"] = tan[3]
    return result


# --------------------------------------------------------------------------- UDYAM
def validate_udyam(value: Any) -> ValidationResult:
    """Validate an Udyam Registration Number (``UDYAM-MH-26-0012345``).

    ``details`` contains ``state_alpha``, ``state_name`` (when known),
    ``district_code`` and ``serial``.
    """
    result = _start("UDYAM", value)
    if not result.is_valid:
        return result
    udyam = result.value
    if not _pattern("UDYAM").match(udyam):
        result.add_error("Udyam number format is invalid (expected UDYAM-XX-00-0000000)")
        return result
    _, alpha, district, serial = udyam.split("-")
    result.details.update(state_alpha=alpha, district_code=district, serial=serial)
    by_alpha = {v["alpha"]: v["name"] for v in state_codes().values()}
    if alpha in by_alpha:
        result.details["state_name"] = by_alpha[alpha]
    return result


# ---------------------------------------------------------------------------- IFSC
def validate_ifsc(value: Any) -> ValidationResult:
    """Validate an IFSC (4-letter bank code, ``0``, 6-char branch code).

    ``details`` contains ``bank_code`` and ``branch_code``. This only checks the
    format; it does not confirm the branch exists (use RBI's IFSC list for that).
    """
    result = _start("IFSC", value)
    if not result.is_valid:
        return result
    ifsc = result.value
    if len(ifsc) != 11:
        result.add_error(f"IFSC must be 11 characters, got {len(ifsc)}")
        return result
    if not _pattern("IFSC").match(ifsc):
        if ifsc[4] != "0":
            result.add_error("5th character of IFSC must be '0'")
        else:
            result.add_error("IFSC format is invalid (expected AAAA0XXXXXX)")
        return result
    result.details.update(bank_code=ifsc[:4], branch_code=ifsc[5:])
    return result


# ------------------------------------------------------------------------- PINCODE
def validate_pincode(value: Any) -> ValidationResult:
    """Validate a 6-digit Indian PIN code and return its postal region."""
    result = _start("PINCODE", value)
    if not result.is_valid:
        return result
    pin = result.value
    if not _pattern("PINCODE").match(pin):
        result.add_error("PIN code must be 6 digits and cannot start with 0")
        return result
    result.details["region"] = id_rules()["pincode_regions"].get(pin[0], "Unknown")
    return result


VALIDATORS: Dict[str, Callable[[Any], ValidationResult]] = {
    "GSTIN": validate_gstin,
    "PAN": validate_pan,
    "TAN": validate_tan,
    "UDYAM": validate_udyam,
    "IFSC": validate_ifsc,
    "PINCODE": validate_pincode,
}


def detect_type(value: Any) -> Optional[str]:
    """Guess the ID type from its shape. Returns ``None`` if nothing fits."""
    text = normalize(value)
    if text.startswith("UDYAM-"):
        return "UDYAM"
    if re.fullmatch(r"[0-9]{6}", text):
        return "PINCODE"
    if len(text) == 15 and text[:2].isdigit():
        return "GSTIN"
    if len(text) == 11 and text[:4].isalpha():
        return "IFSC"
    if len(text) == 10:
        if text[:5].isalpha():
            return "PAN"
        if text[:4].isalpha():
            return "TAN"
    return None


def validate(value: Any, id_type: Optional[str] = None) -> ValidationResult:
    """Validate ``value`` as ``id_type``, auto-detecting the type when omitted."""
    kind = (id_type or detect_type(value) or "").upper()
    if kind not in VALIDATORS:
        result = ValidationResult(id_type=kind or "UNKNOWN", value=normalize(value))
        if id_type:
            result.add_error(f"Unknown id type '{id_type}'. Choose from {', '.join(ID_TYPES)}")
        else:
            result.add_error("Could not detect ID type; pass id_type explicitly")
        return result
    return VALIDATORS[kind](value)


def is_valid(value: Any, id_type: Optional[str] = None) -> bool:
    """Shortcut: ``True`` if ``value`` is a valid identifier."""
    return validate(value, id_type).is_valid
