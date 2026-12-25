<div align="center">

<h1>MAP Compliance Monitoring Project</h1>

<p>
  <strong>An automated Minimum Advertised Price (MAP) compliance monitoring pipeline that standardizes multi-currency seller pricing, evaluates LPP and promotional rules, persists results in MySQL, and generates draft Word warning letters per standardized seller.</strong>
</p>

<p>
  <img src="https://img.shields.io/badge/Python-3.10-0C203A?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10">
  <img src="https://img.shields.io/badge/pandas-Data_Pipeline-153052?style=for-the-badge&logo=pandas&logoColor=white" alt="pandas">
  <img src="https://img.shields.io/badge/MySQL-map__compliance-0F766E?style=for-the-badge&logo=mysql&logoColor=white" alt="MySQL">
  <img src="https://img.shields.io/badge/SQLAlchemy-PyMySQL-0D9488?style=for-the-badge" alt="SQLAlchemy and PyMySQL">
  <img src="https://img.shields.io/badge/python--docx-Draft_Notices-334155?style=for-the-badge" alt="python-docx">
  <img src="https://img.shields.io/badge/FX_API-Frankfurter-D97706?style=for-the-badge" alt="Frankfurter FX API">
</p>

<p>
  <a href="#project-overview">Overview</a> •
  <a href="#key-features">Features</a> •
  <a href="#end-to-end-system-architecture">Architecture</a> •
  <a href="#nine-database-tables">Database Tables</a> •
  <a href="#pricing-and-violation-logic">Violation Logic</a> •
  <a href="#results-and-statistics">Results</a> •
  <a href="#installation-and-setup">Setup</a>
</p>

</div>

---

> **Public Repository Data &amp; Security Notice:** A repository audit identified client-derived records currently tracked in `sql/map_compliance_final.sql` (`45.66 MiB`, containing `INSERT INTO` rows), `outputs/letter_manifest.csv` (`100` seller entries), `outputs/letters/*.docx` (`100` draft notices), and sample rows/local paths in notebook outputs. **No hardcoded passwords or API keys were found.** Unless public distribution of these client-derived records is explicitly authorized, **keep this repository private** until approval is obtained. Removing tracked files from a future commit does **not** erase them from prior Git history. See [`docs/architecture_and_audit.md`](docs/architecture_and_audit.md) for the full audit table and remediation guidance.

---

## Project Overview

The **MAP Compliance Monitoring Project** automates the analytics workflow for monitoring reseller prices against a client’s **Minimum Advertised Price (MAP)** and derived **Lowest Possible Price (LPP)** rules. It consolidates 15 dated seller snapshots, standardizes non-INR prices to **INR**, joins product/category/pricing/promotion/seller lookups, classifies violations, stores nine normalized tables in **MySQL (`map_compliance`)**, and produces **draft Word (`.docx`) warning letters** grouped by standardized (`homologated_name`) seller identity.

This repository covers **data preparation, monitoring, violation classification, MySQL validation, and draft letter generation**. It does **not** send emails automatically, suspend sellers, or run a scheduled production service.

---

## Business Problem

Across multiple marketplaces and regions, sellers advertise identical SKUs under inconsistent seller names and local currencies. Manually reconciling thousands of daily price snapshots against MAP/LPP rules and promotional discounts is slow, error-prone, and difficult to audit. This system provides a repeatable, auditable workflow that consolidates multi-marketplace observations into a structured database and prepares review-ready draft notices grouped per canonical seller.

---

## Key Features

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>Consolidated Seller Pipeline</h3>
      Combines <strong>15 dated seller CSV snapshots</strong> into <strong>147,900 observations</strong>, preserving collection dates and mapping marketplace aliases to canonical seller names.
    </td>
    <td width="50%" valign="top">
      <h3>Multi-Currency Standardization</h3>
      Preserves original local-currency advertised prices while adding currency, historical FX reference rate (Frankfurter API), rate date, and standardized <strong>INR</strong> prices.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>Rule-Based Violation Engine</h3>
      Flags <strong>LPP violations</strong>, <strong>Promotional violations</strong>, and <strong>Both</strong>, while separating <code>4,350</code> unmatched rows as <strong>Not evaluated</strong> instead of falsely marking them compliant.
    </td>
    <td width="50%" valign="top">
      <h3>MySQL Storage &amp; Validation</h3>
      Persists all <strong>9 final tables</strong> in MySQL via SQLAlchemy + PyMySQL (avoiding Workbench UTF-8 CSV import issues) with standalone SQL validation scripts.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>Automated Draft Letter Generation</h3>
      Generates <strong>100 formatted Word (<code>.docx</code>) draft notices</strong>—one per unique homologated seller—complete with <code>letter_manifest.csv</code>, summary <code>README.txt</code>, and ZIP archive.
    </td>
    <td width="50%" valign="top">
      <h3>Human-in-the-Loop Governance</h3>
      Every letter is clearly marked <em>DRAFT — FOR REVIEW ONLY</em>; missing screenshots and live links are flagged honestly as unavailable. <strong>0 emails are sent automatically.</strong>
    </td>
  </tr>
</table>

---

## End-to-End System Architecture

```mermaid
flowchart LR
    classDef src fill:#E2E8F0,stroke:#334155,color:#0F172A,stroke-width:1.5px
    classDef py fill:#0C203A,stroke:#0C203A,color:#FFFFFF,stroke-width:1.5px
    classDef fx fill:#FEF3C7,stroke:#D97706,color:#78350F,stroke-width:1.5px
    classDef rule fill:#0F766E,stroke:#0C203A,color:#FFFFFF,stroke-width:1.5px
    classDef db fill:#153052,stroke:#14B8A6,color:#FFFFFF,stroke-width:1.5px
    classDef out fill:#ECFDF5,stroke:#047857,color:#064E3B,stroke-width:1.5px

    A["Source Files<br/>XML / JSON / YAML / Excel / CSV"]:::src --> B["Python / pandas<br/>Data Preparation"]:::py
    B --> C["Product &amp; Seller<br/>Mapping Tables"]:::py
    C --> D["Seller Price Consolidation<br/>15 Snapshots (147,900 Rows)"]:::py
    D --> E["Currency Standardization<br/>Frankfurter API → INR"]:::fx
    E --> F["Price Monitoring<br/>Lookup Joins (147,900 Rows)"]:::rule
    F --> G["Violation Classification<br/>LPP / Promo / Both / Not Eval"]:::rule
    G --> H[("MySQL Database<br/>map_compliance (9 Tables)")]:::db
    H --> I["Draft Letter Generator<br/>python-docx + SQLAlchemy"]:::py
    I --> J["100 DOCX Drafts<br/>+ Manifest + ZIP"]:::out
```

---

## Data Sources and Preparation

1. **Product &amp; Pricing Reference Files:** Client-provided XML, JSON, YAML, and Excel/CSV sources cleaned into SKU, Product Line (PL), Category Mapping, Price List (MAP/LPP), Promotion, and Seller Mapping lookup tables.
2. **Seller Snapshots:** **15 dated daily seller CSV files** covering **21–30 December 2025** and **1–5 January 2026** (no file was supplied for 31 December 2025). The collection date (`Last time collected` / `Collection_date`) is derived from each snapshot filename.
3. **Data Hygiene:** Duplicate PL+SKU keys checked (`0` duplicates in PL, Category Mapping, Price List, and Promotion tables), generic `"seller"` placeholder excluded from seller mapping, and unmatched promotion records (`4` entries) removed.

---

## Nine Database Tables

Database: `map_compliance` (MySQL). **Row counts below represent the verified project run, not a live database.**

| # | Table Name | Preparation Summary | Verified Rows |
| :-: | --- | --- | ---: |
| 1 | `sku_table` | Cleaned product-number (`PN`) to `SKU` mapping | 1,546 |
| 2 | `pl_table` | Product-line codes mapped to subcategories (e.g., `TON → Toner`, `LJ → Laserjet`, `IJ → Inkjet`) | 1,546 |
| 3 | `price_list_table` | PL/SKU pricing with derived `LPP` calculated from `MAP` and LPP percentage | 1,546 |
| 4 | `seller_mapping_table` | Standardized `Seller_Name` → canonical `Homologated_Name` mapping | 903 |
| 5 | `category_mapping_table` | Derived `Category`, `sub_category`, `PL`, and `SKU` lookup | 1,546 |
| 6 | `promotion_table` | Valid PL/SKU promotional discounts (4 unmatched source rows removed) | 96 |
| 7 | `seller_table` | Combined 15 dated snapshots with original price + currency/FX/INR fields | 147,900 |
| 8 | `price_monitoring_table` | Enriched observations with pricing, promotions, seller identity, and classification | 147,900 |
| 9 | `violation_table` | Filtered subset containing only `LPP violation`, `Promotional violation`, and `Both` | 12,456 |

---

## Seller Data Consolidation

- All 15 dated seller snapshots are concatenated into `seller_table` (`147,900` rows, `13` columns).
- Each row retains `Seller_name`, `SKU`, `Region`, `Marketplace`, original `Advertised_price`, `Screenshot`, `Live_link`, `Last time collected`, `Collection_date`, and the standardized FX/INR columns.
- Marketplace seller-name variations are normalized (`strip().casefold()`) and mapped to `homologated_name` via `seller_mapping_table`, excluding the invalid generic placeholder `"seller"`.

---

## Currency Standardization

The source data dictionary described `Advertised_price` in USD, while MAP and LPP were calculated in INR. Consistent with project mentor guidance to standardize on a single currency, all comparisons use **INR**.

The original `Advertised_price` is preserved inside `seller_table`, and four columns are added:
- `Currency`
- `Exchange_Rate_to_INR`
- `FX_rate_date`
- `Advertised_price_INR`

**Conversion formula:**

```text
Advertised_price_INR = Advertised_price × Exchange_Rate_to_INR
```

- **Exchange-rate source:** Historical reference rates queried from the **Frankfurter API** with `INR` as quote currency, matching the **latest available rate on or before the seller collection date**. For `INR`, the exchange rate is `1`.
- In `price_monitoring_table` and `violation_table`, the standardized INR value is stored under `Advertised_price`.

**Working Region-to-Currency Mapping *(Assumption — Confirm with Data Owner)*:**

| Region | Assumed Currency |
| --- | :---: |
| `IND` | `INR` |
| `USA` | `USD` |
| `UK` | `GBP` |
| `UAE` | `AED` |
| `CAN` | `CAD` |

> **Currency Limitations:** Region was used to infer seller price currency; confirm this convention with the data owner before real-world enforcement. Historical reference rates may also differ from actual marketplace transaction rates. In addition, the flat **USD 10** Print Hardware / Laserjet promotion conversion used a configured value of **₹96.33/USD** rather than a date-specific FX rate.

---

## MAP and LPP Calculation

**MAP** (Minimum Advertised Price) is distinct from **LPP** (Lowest Possible Price). LPP is derived from MAP and the applicable LPP percentage logic table:

```text
LPP = MAP − (MAP × LPP_percentage)
```

Equivalent form:

```text
LPP = MAP × (1 − LPP_percentage)
```

---

## Violation Classification Logic

Implemented in [`notebooks/Final MAP Notebook.ipynb`](notebooks/Final%20MAP%20Notebook.ipynb) (Cells `7` and `12`):

| Classification | Rule / Condition | Status |
| --- | --- | :---: |
| **LPP violation** | `Advertised_price_INR < LPP` (and promotional check is false) | Violation |
| **Promotional violation** | SKU exists in `promotion_table` (`Season` and `Promotional_price` present) **and** `Advertised_price_INR < (MAP_Price − Promotional_price)` | Violation |
| **Both** | Both the LPP check and Promotional check are true | Violation |
| **No violation** | Required MAP/LPP pricing exists and neither implemented check is true | Compliant |
| **Not evaluated** | `MAP_Price` or `LPP` is missing (`4,350` unmatched rows) | Review / Missing |

`Violation_date` is set to the observation’s `Collection_date` for any violation row; it does **not** prove when a violation first began.

> **Important Scope Clarification:** This implementation does **not** detect every unauthorized seller promotion. The source dataset does not record whether a seller actually offered a promotion on a listing, so that separate rule is **not implemented**. Promotion start and end dates are also absent from the source data (only a season label such as `Q4` is stored), so date-window validation is not performed.

---

## MySQL Database Architecture

Logical table relationships verified directly from `notebooks/Final MAP Notebook.ipynb` (Cell `4`) and the DDL in [`sql/schema_reference.sql`](sql/schema_reference.sql). **No SQL `FOREIGN KEY` constraints are defined in the database**—all joins are executed logically in pandas with `many_to_one` validation:

```mermaid
flowchart TB
    classDef fact fill:#0C203A,stroke:#0C203A,color:#FFFFFF,stroke-width:1.5px
    classDef dim fill:#E9EEF4,stroke:#334155,color:#14263D,stroke-width:1.5px
    classDef mon fill:#0F766E,stroke:#0C203A,color:#FFFFFF,stroke-width:2px
    classDef vio fill:#FEF2F2,stroke:#B91C1C,color:#7F1D1D,stroke-width:1.5px

    SKU["sku_table<br/>(PN, SKU) • 1,546"]:::dim -.->|"Upstream SKU prep"| PL["pl_table<br/>(PL, SKU, SUB_CATEGORY) • 1,546"]:::dim
    ST["seller_table<br/>147,900 rows"]:::fact -->|"SKU_key (many:1)"| PM["price_monitoring_table<br/>147,900 rows"]:::mon
    PL -->|"SKU_key (many:1)"| PM
    CM["category_mapping_table<br/>(PL, SKU) • 1,546"]:::dim -->|"PL + SKU_key (many:1)"| PM
    PR["price_list_table<br/>(PL, SKU, MAP, LPP) • 1,546"]:::dim -->|"PL + SKU_key (many:1)"| PM
    PMO["promotion_table<br/>(PL, SKU, Season, Promotion) • 96"]:::dim -->|"PL + SKU_key (many:1)"| PM
    SM["seller_mapping_table<br/>(Seller_Name, Homologated_Name) • 903"]:::dim -->|"seller_key (many:1)"| PM
    PM -->|"Filter: LPP / Promo / Both"| VT["violation_table<br/>12,456 rows"]:::vio
```

**Schema &amp; Import Notes:**
- Clean DDL-only schema (zero data rows): [`sql/schema_reference.sql`](sql/schema_reference.sql).
- `seller_mapping_table`, `seller_table`, `price_monitoring_table`, and `violation_table` use `utf8mb4_unicode_ci` (matching `sql/error.sql`); the remaining 5 reference tables use `utf8mb4_0900_ai_ci`.
- During initial loading, `price_monitoring_table` imported only `62` rows via Workbench CSV importer due to encoding errors; replacing it via pandas + SQLAlchemy + PyMySQL restored all **`147,900` rows**.

---

## SQL Validation

Standalone validation scripts under `sql/`:

| Script | Purpose |
| --- | --- |
| [`sql/MAP project.sql`](sql/MAP%20project.sql) | Creates and selects the `map_compliance` database |
| [`sql/error.sql`](sql/error.sql) | Configures `utf8mb4` / `utf8mb4_unicode_ci` collation |
| [`sql/schema_reference.sql`](sql/schema_reference.sql) | Clean DDL-only definitions for all 9 tables (no client data) |
| [`sql/Violation Type.sql`](sql/Violation%20Type.sql) | Aggregates `price_monitoring_table` counts by `Violation_Type` |
| [`sql/Violation check.sql`](sql/Violation%20check.sql) | Aggregates `violation_table` counts by `Violation_Type` |
| [`sql/Invalid violation record.sql`](sql/Invalid%20violation%20record.sql) | Checks for invalid `No violation` or null `Violation_date` rows in `violation_table` |
| [`sql/Retrieve 1 violation.sql`](sql/Retrieve%201%20violation.sql) | Retrieves the most recent sample `LPP violation` record |

---

## Automated Draft Letter Generation

Script: [`src/Python Script - Letter Generator.py`](src/Python%20Script%20-%20Letter%20Generator.py) (runner notebook: [`src/Violation Letter Generator.ipynb`](src/Violation%20Letter%20Generator.ipynb)).

- Connects interactively to `map_compliance` using `input()` and hidden `getpass()` password entry (no credentials stored in source code or written to output files).
- Reads `violation_table`, groups rows by `homologated_name` (falling back to `seller_name` if missing), and generates **one formatted `.docx` draft per unique recipient** containing all recorded violations for that seller.
- Exports `letter_manifest.csv`, a summary `README.txt`, and a timestamped ZIP archive of the output directory.
- **Drafts only:** flags missing `Screenshot` / `Live_link` values transparently and **does not email or send notices automatically**.

---

## Results and Statistics

*Verified project run (10 October 2026); all totals reconcile across Python, MySQL, and `letter_manifest.csv`.*

### `price_monitoring_table` — 147,900 Rows

| Classification | Rows | Share |
| --- | ---: | ---: |
| No violation | 131,094 | 88.64% |
| Not evaluated | 4,350 | 2.94% |
| LPP violation | 11,762 | 7.95% |
| Promotional violation | 56 | 0.04% |
| Both | 638 | 0.43% |
| **Total** | **147,900** | **100.00%** |

### `violation_table` — 12,456 Rows

| Violation Type | Rows | Share of Violations |
| --- | ---: | ---: |
| LPP violation | 11,762 | 94.43% |
| Promotional violation | 56 | 0.45% |
| Both | 638 | 5.12% |
| **Total** | **12,456** | **100.00%** |

### Draft Letter Generation Summary

| Metric | Value |
| --- | ---: |
| Violation records processed | 12,456 |
| Unique canonical recipients | 100 |
| Draft Word (`.docx`) letters generated | 100 |
| Violation records included across letters | 12,456 |
| Observation date window | `2025-12-21` to `2026-01-05` |
| Emails sent automatically | **0** |

*All letters are drafts requiring human verification before external use.*

---

## Project Structure

<details>
<summary><strong>Click to expand repository structure</strong></summary>

```text
MAP-Compliance-Monitoring-Project/
├── docs/
│   ├── MAP_Project_Documentation.docx      # Full project documentation (Word)
│   └── architecture_and_audit.md           # Schema details & public security audit
├── notebooks/
│   └── Final MAP Notebook.ipynb            # Joins, classification & MySQL loading
├── outputs/
│   ├── README.txt                          # Draft generation run summary
│   ├── letter_manifest.csv                 # ⚠️ Client-derived seller index (audit flagged)
│   └── letters/                            # ⚠️ 100 draft DOCX notices (audit flagged)
├── sql/
│   ├── schema_reference.sql                # Clean DDL-only schema (no data rows)
│   ├── MAP project.sql                     # Database creation
│   ├── error.sql                           # utf8mb4 collation fix
│   ├── Violation Type.sql                  # Monitoring classification summary
│   ├── Violation check.sql                 # Violation breakdown query
│   ├── Invalid violation record.sql        # Integrity check query
│   ├── Retrieve 1 violation.sql            # Sample record query
│   └── map_compliance_final.sql            # ⚠️ 45.66 MiB data dump (audit flagged)
├── src/
│   ├── Python Script - Letter Generator.py # Automated DOCX notice generator
│   ├── Violation Letter Generator.ipynb    # Notebook runner
│   └── README.txt                          # Letter generator usage guide
├── requirements.txt                        # Verified Python dependencies
├── .gitignore
├── .gitattributes
└── README.md
```

</details>

---

## Installation and Setup

```bash
git clone https://github.com/itzzkishore/MAP-Compliance-Monitoring-Project.git
cd MAP-Compliance-Monitoring-Project

python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

Verified dependencies in [`requirements.txt`](requirements.txt): `pandas`, `SQLAlchemy`, `PyMySQL`, `python-docx`.

---

## MySQL Configuration

1. Install and start **MySQL Server** locally (default `localhost:3306`).
2. Create the database with UTF-8 collation using [`sql/MAP project.sql`](sql/MAP%20project.sql) and [`sql/error.sql`](sql/error.sql):
   ```sql
   CREATE DATABASE IF NOT EXISTS map_compliance;
   ALTER DATABASE map_compliance CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
3. To create the **empty 9-table schema** without loading client-derived rows, run [`sql/schema_reference.sql`](sql/schema_reference.sql).

*(Note: No `.env.example` is included because the existing scripts prompt interactively via `input()` and `getpass()` rather than reading environment variables.)*

---

## Running the Notebook

1. Place your authorized intermediate/cleaned CSV tables (`seller_table.csv`, `PL TABLE.csv`, `category_mapping_table.csv`, `price_list_table.csv`, `promotion table.csv`, `Seller Mapping Table.csv`, etc.) in the working directory expected by the notebook.
2. Open and execute [`notebooks/Final MAP Notebook.ipynb`](notebooks/Final%20MAP%20Notebook.ipynb) cell by cell.
3. Enter your MySQL credentials when prompted (hidden password input).
4. Verify the final row counts and classifications using [`sql/Violation Type.sql`](sql/Violation%20Type.sql), [`sql/Violation check.sql`](sql/Violation%20check.sql), and [`sql/Invalid violation record.sql`](sql/Invalid%20violation%20record.sql).

---

## Generating Draft Letters

Run [`src/Violation Letter Generator.ipynb`](src/Violation%20Letter%20Generator.ipynb) or invoke the script directly:

```bash
python "src/Python Script - Letter Generator.py"
```

When prompted, enter your MySQL username (default `root`), password (hidden), host (default `localhost`), and port (default `3306`). Outputs are written to a timestamped folder `MAP_Violation_Letters_YYYYMMDD_HHMMSS/` containing `letters/`, `letter_manifest.csv`, `README.txt`, plus a companion `.zip` archive.

---

## Limitations

- **Unmatched records:** `4,350` rows (`2.94%`) are marked `Not evaluated` due to missing MAP/LPP product pricing matches.
- **Currency mapping assumption:** Region-to-Currency mapping requires formal confirmation with the data owner.
- **Historical FX variance:** Frankfurter API reference rates may differ from actual marketplace transaction conversion rates; the USD 10 promotion conversion used a flat configured `₹96.33/USD`.
- **Promotion dates unavailable:** Season labels exist, but promotion start/end effective dates are not in the source dataset.
- **Unauthorized seller promotions:** The dataset does not record whether a seller actually offered a promotion, so that rule cannot currently be evaluated.
- **Incomplete evidence:** Many `Screenshot` and `Live_link` values are blank/null in source data (columns typed `double` in the exported DDL).
- **Manual review required:** Draft letters must be reviewed for recipient accuracy, policy wording, and evidence before sending.
- **No automated delivery or enforcement:** No email sending, scheduling, reminder workflows, or seller suspensions are implemented.

---

## Future Improvements

*(Proposed enhancements — not yet implemented)*

- Investigate and resolve the `4,350` unmatched SKU/product-pricing records.
- Confirm official marketplace currency rules and date-specific promotional FX handling.
- Add promotion start/end effective-date validation and seller-offered promotion tracking.
- Populate and verify listing screenshots and live URLs as structured text fields (`TEXT` / `VARCHAR`).
- Add formal SQL primary/foreign keys, indexes, and unified `utf8mb4_unicode_ci` collation across all tables.
- Implement scheduled price monitoring, reviewer approval workflow, and environment-variable configuration.

---

## Author

<div align="center">

**Kishorekumar S**  
*Aspiring AI/ML Engineer | EEE Graduate | Chennai, India*

[![GitHub](https://img.shields.io/badge/GitHub-itzzkishore-0C203A?style=for-the-badge&logo=github&logoColor=white)](https://github.com/itzzkishore)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-kishorekumar--eee-0F766E?style=for-the-badge&logo=linkedin&logoColor=white)](https://linkedin.com/in/kishorekumar-eee)
[![Email](https://img.shields.io/badge/Email-kishorekumar.eee08%40gmail.com-153052?style=for-the-badge&logo=gmail&logoColor=white)](mailto:kishorekumar.eee08@gmail.com)

</div>
