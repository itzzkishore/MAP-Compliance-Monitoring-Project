# MAP Compliance Monitoring Project

**Project:** Minimum Advertised Price (MAP) Policies Compliance  
**Documentation date:** 10 October 2026  
**Database:** `map_compliance` (MySQL)  
**Implementation:** Python/pandas + MySQL + draft Word-letter generation

## 1. Project objective

The project prepares seller and product pricing data, compares advertised prices with the applicable Lowest Possible Price (LPP), applies the approved promotion-price check for SKUs listed in the Promotion Table, stores the results in MySQL, and generates draft warning letters grouped by standardized seller.

The current implementation covers data preparation, price monitoring, violation classification, MySQL storage, validation, and **draft** letter generation. It does not send emails, enforce suspensions, or run a production scheduler.

## 2. End-to-end workflow

1. **Prepare source tables** from client-provided XML, JSON, YAML, Excel, and CSV files.
2. **Clean and standardize product lookups**: SKU, product line (PL), subcategory, category, MAP/LPP, seller-name mapping, and promotions.
3. **Combine 15 seller snapshots** into one Seller Table (147,900 rows), carrying the collection date from each source filename.
4. **Standardize advertised prices to INR** while retaining the original local-currency price and adding currency, exchange rate, rate date, and converted price fields.
5. **Enrich seller observations** by joining product, category, price-list, promotion, and seller-mapping data.
6. **Classify observations** as LPP violation, promotional violation, both, no violation, or not evaluated.
7. **Save Price Monitoring and Violation CSVs**, load all nine final tables into MySQL, and validate row counts and classifications.
8. **Generate draft Word letters** from `map_compliance.violation_table`, one per unique canonical seller, plus a manifest and ZIP archive.

## 3. Tools used

- **Python / Jupyter Notebook:** preparation, joins, calculations, validation, and orchestration.
- **pandas:** CSV/XML/JSON/YAML/Excel data processing and table operations.
- **MySQL Server + MySQL Workbench:** project database and SQL validation.
- **SQLAlchemy + PyMySQL:** write pandas DataFrames to MySQL; used to bypass Workbench CSV importer encoding errors for certain Unicode-heavy files.
- **python-docx:** create `.docx` warning-letter drafts.
- **Frankfurter historical exchange-rate API:** reference FX rates used for advertised-price standardization.

## 4. Source tables and preparation

| Final table | Main preparation | Final rows |
|---|---|---:|
| `sku_table` | Parsed product-number/SKU source; resolved duplicate/unusable SKU records according to the supplied project files | 1,546 |
| `pl_table` | Parsed product-line codes and mapped suffixes to subcategories (for example, TON → Toner, LJ → Laserjet, IJ → Inkjet) | 1,546 |
| `price_list_table` | Joined product-line/SKU pricing; calculated LPP from MAP and the LPP logic table | 1,546 |
| `seller_mapping_table` | Standardized source seller-name fields to `Seller_Name` and `Homologated_Name` | 903 |
| `category_mapping_table` | Derived Category, sub_category, PL and SKU from the cleaned product mapping | 1,546 |
| `promotion_table` | Matched source promotions to valid PL/SKU combinations; removed four unmatched source entries | 96 |
| `seller_table` | Combined 15 dated seller CSV snapshots; kept original prices and added currency/FX/INR fields | 147,900 |
| `price_monitoring_table` | Joined seller observations to product, category, MAP/LPP, promotion and seller mapping data | 147,900 |
| `violation_table` | Filtered observations classified as LPP violation, Promotional violation, or Both; includes evidence fields when available | 12,456 |

### Seller snapshot dates

The supplied daily files cover 21–30 December 2025 and 1–5 January 2026 (15 files total). No 31 December 2025 file was supplied. The `Last time collected`/`Collection_date` value is derived from each source filename.

## 5. Currency standardization

The project's data dictionary describes advertised price in USD. The mentor allowed either USD or INR provided the project used one currency consistently. This implementation uses INR because MAP and LPP were already calculated in INR.

Working Region-to-Currency mapping used:

| Region | Currency |
|---|---|
| `IND` | INR |
| `USA` | USD |
| `UK` | GBP |
| `UAE` | AED |
| `CAN` | CAD |

For each non-INR currency, the script requested historical reference rates with INR as the quote currency and matched the latest rate available on or before each collection date. For INR, the rate is 1. The converted field is:

`Advertised_price_INR = Advertised_price × Exchange_Rate_to_INR`

The original `Advertised_price` is preserved in `seller_table`; `Advertised_price_INR` is used as the standardized price in `price_monitoring_table` and `violation_table` under the output field name `Advertised_price`.

**Assumption to document:** Region was used to infer price currency. Confirm this convention with the data owner before using the results for real-world enforcement. Historical reference rates may differ from a seller's actual transaction or marketplace conversion rate. The flat USD 10 promotion for Print Hardware/Laserjet was converted using the configured value of ₹96.33/USD; this was not a date-specific promotion conversion.

## 6. Pricing and violation logic

### LPP calculation

LPP was derived from the provided LPP logic percentage:

`LPP = MAP − (MAP × LPP_percentage)`

Equivalent form: `LPP = MAP × (1 − LPP_percentage)`.

### Violation classifications

- **LPP violation:** `Advertised_price_INR < LPP`.
- **Promotional violation:** the SKU is present in the Promotion Table and the INR advertised price is below `MAP − Promotion` (Promotion represents the discount amount).
- **Both:** both checks are true.
- **No violation:** pricing fields are available and neither implemented check is true.
- **Not evaluated:** MAP or LPP is missing; this was applied to the 4,350 seller rows with unmatched SKU/product pricing so they are not incorrectly counted as compliant.

The separate rule for an unauthorized seller-offered promotion was **not implemented**, because the source data does not record whether a seller actually offered a promotion. Promotion-season start/end dates were also not available; the table records season Q4 but the workflow does not validate a date-effective promotional window.

## 7. Final MySQL row counts

Database: `map_compliance`

| MySQL table | Verified rows |
|---|---:|
| `sku_table` | 1,546 |
| `pl_table` | 1,546 |
| `price_list_table` | 1,546 |
| `seller_mapping_table` | 903 |
| `category_mapping_table` | 1,546 |
| `promotion_table` | 96 |
| `seller_table` | 147,900 |
| `price_monitoring_table` | 147,900 |
| `violation_table` | 12,456 |

All nine table row counts were verified in MySQL Workbench. The Price Monitoring table initially imported with only 62 rows; it was replaced from the complete CSV via pandas/SQLAlchemy, and the final count was re-verified at 147,900.

## 8. Final classification results

`price_monitoring_table` (147,900 rows):

| Classification | Rows |
|---|---:|
| No violation | 131,094 |
| Not evaluated | 4,350 |
| LPP violation | 11,762 |
| Promotional violation | 56 |
| Both | 638 |
| **Total** | **147,900** |

`violation_table` (12,456 rows):

| Violation type | Rows |
|---|---:|
| LPP violation | 11,762 |
| Promotional violation | 56 |
| Both | 638 |
| **Total** | **12,456** |

Validation checks confirmed that the classification totals reconcile, all 12,456 violation records have a violation date, and `violation_table` contains zero `No violation` records. `Violation_date` is based on the seller-price collection date for the observation; it does not prove when a violation first began.

## 9. Automatic draft-letter generation

Script: `generate_all_map_violation_letters.py`  
Run from the Jupyter notebook:

```python
%pip install pandas sqlalchemy pymysql python-docx
%run generate_all_map_violation_letters.py
```

The script prompts for MySQL connection details, reads `map_compliance.violation_table`, groups rows by `homologated_name` (falling back to `seller_name` if needed), and creates one draft Word document per unique recipient. All observations for that recipient are included in the letter. The script also writes `letter_manifest.csv`, a `README.txt` summary, and a ZIP archive of the output folder.

Verified run on 10 October 2026:

- Violation rows read: **12,456**
- Unique recipients: **100**
- Draft letters generated: **100**
- Violation records included across the letters: **12,456**
- Messages sent automatically: **0**

The generated letters are drafts. Review the recipient name, data, policy/legal wording, available evidence, and listing links before any real notice is sent. Many source Screenshot and Live_link fields may be empty.

## 10. Reproduction and validation checklist

1. Install Python dependencies shown above in the notebook environment.
2. Place the source files and `generate_all_map_violation_letters.py` in the appropriate working folders.
3. Run the preparation notebook cells in order to recreate the cleaned CSVs.
4. Load the nine final tables into the MySQL `map_compliance` database. CSV import encoding issues in Workbench were resolved by pandas/SQLAlchemy with a UTF-8-capable MySQL connection for the affected tables.
5. Verify all nine row counts against the table in Section 7.
6. Run the classification-count query in MySQL and verify the totals in Section 8.
7. Run the letter generator and verify `Letters generated: 100` and `Violation records included: 12,456` for the current dataset.
8. Export a **final** `map_compliance` SQL backup after the last classification change; do not rely only on an earlier pre-correction dump.

## 11. Limitations and next improvements

- **4,350 not evaluated:** these rows do not have matching product pricing in the PL/Price List lookup; investigate unmatched SKU mapping if complete coverage is required.
- **Currency convention:** confirm the Region-to-Currency mapping and accepted reference-rate policy with the mentor/data owner.
- **Promotion period:** promotion records have season labels but no start/end dates in the available data.
- **Seller promotion evidence:** no field shows an actual seller-promoted price or whether a seller offered a discount, so the unauthorized-promotion rule cannot be checked.
- **Evidence availability:** screenshots and live links were not populated for many source rows.
- **Operational enforcement:** emails, reminder/follow-up scheduling, repeat-violation enforcement, and category suspension are not implemented in this deliverable.
- **Manual review:** all generated letters require human review before external use.

## 12. Deliverables

- Cleaned CSVs for all nine tables
- Python/Jupyter preparation and violation-classification workflow
- MySQL database `map_compliance`
- `generate_all_map_violation_letters.py`
- 100 generated draft `.docx` letters for the verified run
- `letter_manifest.csv` and generated ZIP archive
- This README and the full Word documentation (`MAP_Project_Documentation.docx`)
- Final SQL export `map_compliance_final.sql` (ensure it is exported after the latest correction)

## Glossary

- **MAP:** Minimum Advertised Price set by the client.
- **LPP:** Lowest Possible Price calculated from MAP and the LPP logic percentage.
- **SKU:** Stock Keeping Unit/product identifier.
- **PL:** Product Line.
- **Homologated name:** Canonical/standardized seller identity used to group sellers across marketplace naming variations.
- **Advertised price (INR):** seller advertised price standardized to INR for consistent comparisons.
