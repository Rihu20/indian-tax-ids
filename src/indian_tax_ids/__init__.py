"""indian-tax-ids: validate and parse Indian tax & business identifiers."""

__version__ = "0.1.0"

from .bulk import BulkReport, validate_file, validate_values, write_report
from .validators import (
    GSTIN_KINDS,
    ID_TYPES,
    ValidationResult,
    gstin_kind,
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

__all__ = [
    "__version__",
    "ID_TYPES",
    "GSTIN_KINDS",
    "gstin_kind",
    "ValidationResult",
    "BulkReport",
    "detect_type",
    "gstin_check_digit",
    "is_valid",
    "normalize",
    "validate",
    "validate_gstin",
    "validate_pan",
    "validate_tan",
    "validate_udyam",
    "validate_ifsc",
    "validate_pincode",
    "validate_file",
    "validate_values",
    "write_report",
]
