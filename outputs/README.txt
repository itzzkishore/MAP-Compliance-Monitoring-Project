MAP VIOLATION LETTER OUTPUTS DIRECTORY
========================================

This directory is reserved for locally generated draft warning letters and
recipient manifests produced by:
  src/Python Script - Letter Generator.py

IMPORTANT NOTES
---------------
- Draft letters and `letter_manifest.csv` are generated locally from an
  authorized `map_compliance.violation_table` MySQL database.
- Real seller-specific `.docx` notices, `letter_manifest.csv`, and ZIP
  archives are intentionally excluded from GitHub to protect client-derived
  pricing and seller records.
- The letter generator creates one draft Word document (`.docx`) per unique
  canonical seller identity (`homologated_name`, falling back to `seller_name`).
- Generated notices are DRAFTS ONLY and require human verification of
  recipient identity, pricing policy, and supporting evidence before any
  external use.
- No emails are automatically sent by this project.
