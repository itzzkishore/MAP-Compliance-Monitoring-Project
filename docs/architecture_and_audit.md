# Architecture & Public Repository Sanitization Notes

> **Project Provenance:** Industry-derived MAP Compliance Monitoring workflow completed through ProITbridge training using modified project datasets.  
> **Repository:** `https://github.com/itzzkishore/MAP-Compliance-Monitoring-Project`

## 1. Security Sanitization Summary

To prepare this repository for safe public portfolio review, client-derived data artifacts were removed from the working tree and purged from Git history:

| Artifact | Action Taken | Reason |
| --- | --- | --- |
| `sql/map_compliance_final.sql` | Removed from working tree & Git history; excluded in `.gitignore` | Contained full `INSERT INTO` dumps with client-derived SKU, seller, and pricing records. Replaced in Git by DDL-only `sql/schema_reference.sql`. |
| `outputs/letter_manifest.csv` | Removed from working tree & Git history; excluded in `.gitignore` | Contained seller identities, marketplace aliases, and per-seller violation counts. |
| `outputs/letters/*.docx` | Removed from working tree & Git history; excluded in `.gitignore` | Contained generated seller-specific warning notices with SKU and pricing records. |
| `notebooks/Final MAP Notebook.ipynb` | Cleared execution outputs & counts; preserved all code & markdown | Removed sample SKU/seller/violation output previews and local Windows file paths. |
| `src/Violation Letter Generator.ipynb` | Cleared execution outputs & counts; preserved all code & markdown | Removed local Windows file paths from pip/notebook outputs. |
| `docs/MAP_Project_Documentation.docx` | Audited (properties, headers, footers, paragraphs, tables) & retained | Zero credentials, zero emails/URLs, zero local paths, and zero raw seller records found. |
| `src/Python Script - Letter Generator.py` | Audited & retained unchanged | Zero hardcoded credentials; prompts interactively via `input()` and `getpass()`. |
| `sql/*.sql` (6 small scripts + `schema_reference.sql`) | Audited & retained | Clean DDL and aggregate validation queries only; zero data rows or credentials. |

## 2. Verified Database Design & Logical Join Keys

The MySQL database (`map_compliance`) defines **nine tables** and **zero formal SQL `FOREIGN KEY` constraints**. All joins are performed logically in Python/pandas (`many_to_one` validation) during `notebooks/Final MAP Notebook.ipynb`:

- `seller_table` ⟶ `pl_table`: left join on normalized `SKU` (`SKU_key`, trimmed & uppercased) → adds `PL`, `SUB_CATEGORY`.
- `price_monitoring` ⟶ `category_mapping_table`: left join on `(PL, SKU_key)` → adds `Category`, `sub_category`.
- `price_monitoring` ⟶ `price_list_table`: left join on `(PL, SKU_key)` → adds `MAP`, `LPP`.
- `price_monitoring` ⟶ `promotion_table`: left join on `(PL, SKU_key)` → adds `Season`, `Promotion`.
- `price_monitoring` ⟶ `seller_mapping_table`: left join on normalized `Seller_name` (`seller_key`, trimmed & lowercased, excluding generic `"seller"`) → adds `Homologated_Name`.
- `violation_table`: filtered subset of `price_monitoring_table` where `lpp_violation | promotional_violation` is true.
- `sku_table` (`PN`, `SKU`): used in upstream product-number-to-SKU preparation before the final merge stage.

### Schema Notes Observed in DDL
- **Mixed collations**: `category_mapping_table`, `pl_table`, `price_list_table`, `promotion_table`, and `sku_table` use `utf8mb4_0900_ai_ci`, while `seller_mapping_table`, `seller_table`, `price_monitoring_table`, and `violation_table` use `utf8mb4_unicode_ci` (matching `sql/error.sql`).
- **Evidence column types**: `Screenshot` and `Live_link` are typed `double DEFAULT NULL` in the exported DDL due to empty/null values during pandas/MySQL loading.
- **Interactive credentials**: `src/Python Script - Letter Generator.py` collects MySQL connection settings interactively via `input()` and `getpass()` rather than environment variables, so no `.env.example` file is included.
