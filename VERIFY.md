# Items to verify against official sources

Please check each item and update `last_verified` in the data file once confirmed.

| # | Item | Where | Why unsure | Official source to check |
|---|------|-------|-----------|--------------------------|
| 1 | Full GST state code list (01–38, 97, 99) and names | `data/state_codes.json` | Code 25 (Daman & Diu) merged into 26 in 2020; confirm whether portal still accepts 25. Confirm 97/99 usage. | GST portal state code list; CBIC notifications on DNH & DD merger |
| 2 | 2-letter state abbreviations used in Udyam numbers (e.g. `AD` for new Andhra Pradesh, `OD` vs `OR`, `TS` vs `TG`, `UK` vs `UT`) | `data/state_codes.json` → `alpha` | Udyam portal abbreviations are not formally published; Telangana may use `TG` after 2024 vehicle-code change | udyamregistration.gov.in sample certificates |
| 3 | PAN 4th-character holder types (P, C, H, F, A, T, B, L, J, G) | `data/id_rules.json` | Confirm no new codes (e.g. `K` for Krish/other) have been introduced | incometaxindia.gov.in PAN structure page |
| 4 | Regular GSTIN regex: 13th char `[1-9A-Z]`, 14th char fixed `Z` | `data/id_rules.json` → `gstin_patterns.regular` | | GSTN GSTIN structure / Rule 10 CGST Rules |
| 4a | **TDS deductor GSTIN**: state + TAN (10) + entity char + `D` + check | `gstin_patterns.tds` | Reconstructed from published samples | GST REG-07 certificates |
| 4b | **TCS collector GSTIN**: state + PAN + entity char + `C` + check | `gstin_patterns.tcs` | As above | GST REG-07 (Sec 52) |
| 4c | **UIN** (UN bodies/embassies): state + 2-digit year + 3-letter country/org code + 5-digit serial + `UN` + check | `gstin_patterns.uin` | Layout inferred from sample UINs like `0717UNO00157UN?` | GST REG-13 |
| 4d | **NRTP**: state + year + country code + serial + `NR` + check | `gstin_patterns.nrtp` | Least certain layout | GST REG-09 |
| 4e | **OIDAR**: `99` + year + country code + serial + `OS` + check (state must be 99) | `gstin_patterns.oidar` | Inferred from samples like `9917USA29001OS?` | GST REG-10 |
| 4f | The mod-36 check digit applies to all special kinds | `validators.py` | Confirm for UIN/NRTP/OIDAR with real numbers | GSTN |
| 5 | GSTIN check-digit algorithm (mod-36, factors 1/2) | `validators.py::gstin_check_digit` | Verified against the widely published sample `27AAPFU0939F1ZV`; please also test with a few real GSTINs you own | GSTN |
| 6 | PIN code first-digit regions | `data/id_rules.json` → `pincode_regions` | Region-to-state mapping is a simplification | India Post |
| 7 | Udyam format `UDYAM-XX-00-0000000` (7-digit serial) | `data/id_rules.json` | Confirm serial length is always 7 | udyamregistration.gov.in |
