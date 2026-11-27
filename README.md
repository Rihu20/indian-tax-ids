# indian-tax-ids

> Validate and parse Indian GSTIN, PAN, TAN, Udyam, IFSC and PIN codes — including the official GSTIN check digit — from Python or the command line.

[![CI](https://github.com/Rihu20/indian-tax-ids/actions/workflows/ci.yml/badge.svg)](https://github.com/Rihu20/indian-tax-ids/actions)
![Python](https://img.shields.io/badge/python-3.9%2B-blue) ![License: MIT](https://img.shields.io/badge/license-MIT-green)

- **GSTIN**: format, mod-36 check digit, state code → state name, embedded PAN + holder type,
  and special kinds — TDS deductor (TAN-based, `D`), TCS collector (`C`), UN bodies/embassies
  (UIN), NRTP and OIDAR — reported in `details["kind"]`
- **PAN**: format, 4th-character holder type (Individual, Company, HUF, Firm, Trust …)
- **TAN**, **Udyam**, **IFSC**, **PIN code** (with postal region)
- **Bulk mode**: validate a column in a CSV/Excel file and get an error report
- Zero required dependencies (`openpyxl` only for Excel)

## Install

```bash
pip install indian-tax-ids            # core, CSV support
pip install "indian-tax-ids[excel]"   # + Excel (.xlsx) support
```

## Usage

### 1. Validate a GSTIN and read its parts

```python
from indian_tax_ids import validate_gstin

r = validate_gstin("27AAPFU0939F1ZV")
print(r.is_valid)                    # True
print(r.details["state_name"])       # Maharashtra
print(r.details["pan"])              # AAPFU0939F
print(r.details["pan_holder_type"])  # Firm / Limited Liability Partnership
```

### 2. Get readable errors

```python
r = validate_gstin("27AAPFU0939F1ZX")
print(r.errors)   # ["Check digit mismatch: expected 'V', found 'X'"]
```

### 3. Compute a GSTIN check digit

```python
from indian_tax_ids import gstin_check_digit
gstin_check_digit("27AAPFU0939F1Z")   # 'V'
```

### 4. PAN holder type

```python
from indian_tax_ids import validate_pan
validate_pan("AAACR5055K").details["holder_type"]   # 'Company'
```

### 5. Auto-detect any ID

```python
from indian_tax_ids import validate, is_valid

validate("SBIN0001234").details        # {'bank_code': 'SBIN', 'branch_code': '001234'}
validate("UDYAM-MH-26-0012345").id_type  # 'UDYAM'
is_valid("400001")                     # True (PIN code)
```

### 6. Bulk-validate an Excel/CSV column

```python
from indian_tax_ids import validate_file

report = validate_file("parties.xlsx", column="GSTIN", id_type="GSTIN",
                       output="gstin_errors.xlsx", only_errors=True)
print(report.total, report.valid, report.invalid)
```

### 7. Command line

```bash
indian-tax-ids check 27AAPFU0939F1ZV
indian-tax-ids check ABCPE1234F MUMA12345B --json
indian-tax-ids bulk parties.xlsx --column GSTIN --out report.xlsx --only-errors
```

Exit code is `0` if everything is valid, `1` if anything is invalid, `2` for usage errors — handy in scripts and CI.

## Data files

State codes, regex patterns, PAN holder types and PIN regions live in
`src/indian_tax_ids/data/*.json`, each with a `source` and `last_verified` date.
See [VERIFY.md](VERIFY.md) for items to cross-check.

## What this does *not* do

- It checks **structure**, not **existence**. A well-formed GSTIN may still be
  cancelled or never issued — use the GST portal "Search Taxpayer" for that.
- The PAN 10th-character check algorithm is not public, so it is not verified.
- Special GSTIN formats (TDS, TCS, UIN, NRTP, OIDAR) are recognised by shape and
  check digit; their exact layouts are listed in [VERIFY.md](VERIFY.md).

```python
validate_gstin("07DELA12345B1D" + "?")   # replace ? with the check digit
validate_gstin(g).details["kind"]          # 'regular' | 'tds' | 'tcs' | 'uin' | 'nrtp' | 'oidar'
```

## हिंदी सारांश

`indian-tax-ids` एक Python लाइब्रेरी है जो GSTIN, PAN, TAN, Udyam, IFSC और पिनकोड
की जाँच करती है। GSTIN का चेक-डिजिट, राज्य का नाम और उसमें छिपा PAN भी बताती है।
Excel/CSV फ़ाइल के पूरे कॉलम की एक साथ जाँच करके गलतियों की रिपोर्ट बना सकती है।
कमांड लाइन से: `indian-tax-ids check <id>`।

## Contributing

Contributions are welcome, especially from first-timers! Read
[CONTRIBUTING.md](CONTRIBUTING.md), pick something from
[GOOD_FIRST_ISSUES.md](GOOD_FIRST_ISSUES.md), and please follow our
[Code of Conduct](CODE_OF_CONDUCT.md). Never commit real people's PAN/GSTIN in tests.

## License

MIT © Himanshu Dhyani
