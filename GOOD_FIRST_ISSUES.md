# Good First Issues

Pick one, comment on the matching GitHub issue (or open one), and send a PR.

1. **Country-code lookup for UIN/NRTP/OIDAR** — add `data/country_codes.json`
   (ISO 3166 alpha-3 + GSTN's UN-organisation codes) and return `country_name`
   in `details`. *Files:* `validators.py`, `data/`.

2. **CIN and LLPIN validators** — Company Identification Number (21 chars) and
   LLP Identification Number (`AAA-1234`). Add patterns to `data/id_rules.json`,
   a validator, tests, and CLI type choice.

3. **Aadhaar Verhoeff checksum (format only, masked)** — validate 12-digit
   Aadhaar structure + Verhoeff check digit, and add a `mask()` helper that
   shows only the last 4 digits. Never log full numbers.

4. **IFSC bank-name lookup** — add an optional `data/bank_codes.json` mapping
   4-letter bank codes to bank names (source: RBI), and return `bank_name` in
   `details`.

5. **Pandas helper** — add `validate_series(series, id_type)` returning a
   DataFrame of results, without making pandas a hard dependency (import lazily).
