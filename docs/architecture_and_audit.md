# Architecture Notes & Public Repository Security Audit

> **Audit Date:** 25 December 2026  
> **Repository:** `https://github.com/itzzkishore/MAP-Compliance-Monitoring-Project`

## 1. Security & Sensitive Data Audit Summary

| Artifact | Size / Count | Finding | Risk | Recommendation |
| --- | --- | --- | :---: | --- |
| `sql/map_compliance_final.sql` | 45.66 MiB (`47,878,365` B) | Contains 9 `CREATE TABLE` statements **and** 53 multi-row `INSERT INTO` batches with full SKU, seller, advertised price, MAP/LPP, and violation records (0 credentials, 0 FKs). | **High** | Keep repo **private** unless client/data-owner sharing is approved; otherwise remove from tracking and keep only `sql/schema_reference.sql`. |
| `outputs/letter_manifest.csv` | `27,958` B (`100` rows) | Contains 100 real-world seller/marketplace names, alias mappings, violation counts, and observation date ranges. | **High** | Same as above: exclude from public repository unless explicitly approved. |
| `outputs/letters/*.docx` | `100` files (`4.53` MiB) | Draft Word notices containing seller identities, SKUs, PLs, marketplaces, regions, MAP/LPP prices, advertised prices, and violation dates. | **High** | Same as above: remove from public tracking or replace with a single synthetic/redacted sample if needed. |
| `notebooks/Final MAP Notebook.ipynb` | `14` cells (`13` outputs) | Zero hardcoded passwords (`getpass` used). Cells `3, 4, 5` output sample SKUs, seller rows, and violation rows; cells `8, 11` output local Windows paths. | **Medium** | Clear sample data & local-path outputs before keeping the repository public. |
| `src/Violation Letter Generator.ipynb` | `3` cells (`2` outputs) | Zero hardcoded passwords. Cells `0, 1` output local Windows paths. | **Low** | Clear notebook outputs before sharing publicly. |
| `src/Python Script - Letter Generator.py` | `558` lines | Zero hardcoded credentials; uses `input()` and `getpass()`. | **Low** | Safe to publish. |
| `sql/*.sql` (6 small scripts) | `66–310` B each | Clean DDL/validation queries; zero credentials, zero data rows. | **Low** | Safe to publish. |
| `docs/MAP_Project_Documentation.docx` | `133` paras, `20` tables | Zero emails, zero phones, zero local paths, zero credentials; references client/mentor methodology. | **Low** | Review wording once if client confidentiality rules apply. |

### Important Git History Notice

- **Removing a file in a new commit does NOT remove it from Git history.** Previously committed versions of `sql/map_compliance_final.sql`, `outputs/letter_manifest.csv`, and `outputs/letters/*.docx` remain accessible in earlier commits (`0336f83`, `34f59f0`) unless history is explicitly rewritten or the repository is deleted/recreated cleanly after approval.
- Adding already-tracked files to `.gitignore` only prevents **future** untracked additions—it does **not** untrack files already in Git.
- No files were silently deleted and no Git history rewrite / force-push was performed.
- **Recommendation:** Keep this repository **private** until data-owner approval is confirmed for any client-derived pricing, SKU, or seller records.

## 2. Verified Database Design & Logical Join Keys

The MySQL database (`map_compliance`) contains **nine tables** and **zero formal SQL `FOREIGN KEY` constraints**. All joins are performed logically in Python/pandas (`many_to_one` validation) during `notebooks/Final MAP Notebook.ipynb`:

- `seller_table` ⟶ `pl_table`: left join on normalized `SKU` (`SKU_key`, trimmed & uppercased) → adds `PL`, `SUB_CATEGORY`.
- `price_monitoring` ⟶ `category_mapping_table`: left join on `(PL, SKU_key)` → adds `Category`, `sub_category`.
- `price_monitoring` ⟶ `price_list_table`: left join on `(PL, SKU_key)` → adds `MAP`, `LPP`.
- `price_monitoring` ⟶ `promotion_table`: left join on `(PL, SKU_key)` → adds `Season`, `Promotion`.
- `price_monitoring` ⟶ `seller_mapping_table`: left join on normalized `Seller_name` (`seller_key`, trimmed & lowercased, excluding generic `"seller"`) → adds `Homologated_Name`.
- `violation_table`: filtered subset of `price_monitoring_table` where `lpp_violation | promotional_violation` is true.
- `sku_table` (`PN`, `SKU`): used in upstream product-number-to-SKU preparation before the final merge stage.

### Schema Notes Observed in DDL
- **Mixed collations**: `category_mapping_table`, `pl_table`, `price_list_table`, `promotion_table`, and `sku_table` use `utf8mb4_0900_ai_ci`, while `seller_mapping_table`, `seller_table`, `price_monitoring_table`, and `violation_table` use `utf8mb4_unicode_ci` (matching `sql/error.sql`).
- **Evidence column types**: `Screenshot` and `Live_link` are typed `double DEFAULT NULL` in the exported dump due to empty/null values during pandas/MySQL loading.
- **No `.env.example` added**: `src/Python Script - Letter Generator.py` collects MySQL connection settings interactively via `input()` and `getpass()` rather than reading environment variables, so an `.env.example` file would be misleading without refactoring the script.
