# Changelog

All notable changes to this project are documented here. Format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow
[SemVer](https://semver.org/).

## [Unreleased]

### Added
- Special GSTIN kinds: TDS deductor (TAN-based, `D`), TCS collector (`C`), UIN
  (UN bodies/embassies), NRTP and OIDAR. `details["kind"]` and `details["kind_name"]`
  on every valid-shape GSTIN; check digit verified for all kinds; `gstin_kind()` helper.
- GSTIN patterns moved to `data/id_rules.json` → `gstin_patterns`.

## [0.1.0] - 2026-11-27

### Added
- Validators for GSTIN (format, check digit, state, embedded PAN), PAN (holder
  type), TAN, Udyam, IFSC and PIN code.
- `detect_type()` / `validate()` auto-detection.
- Bulk validation of CSV/Excel columns with CSV/Excel error reports.
- `indian-tax-ids` CLI with `check` and `bulk` commands.
- Data files with source and `last_verified` metadata.
