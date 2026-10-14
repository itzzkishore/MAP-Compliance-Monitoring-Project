"""Generate one draft MAP violation letter per violating seller from MySQL.

Run from the user's Python notebook environment after installing:
    %pip install pandas sqlalchemy pymysql python-docx

The script reads map_compliance.violation_table, creates one DOCX per
homologated seller (including every violation row for that seller), and writes
an index/summary plus a ZIP archive. It does not email or send the letters.
"""

from __future__ import annotations

import re
import sys
import zipfile
from collections import Counter
from datetime import date, datetime
from getpass import getpass
from pathlib import Path
from typing import Any

import pandas as pd
from sqlalchemy import URL, create_engine, text
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


# Visual styling for the draft letters.
NAVY = "183153"
BLUE_LIGHT = "EAF2F8"
PALE = "F4F7FA"
GRAY = "5D6975"
RED = "9C2F2F"
BORDER = "D6DEE7"

REQUIRED_COLUMNS = [
    "Violation_Type",
    "Violation_date",
    "homologated_name",
    "seller_name",
    "SKU",
    "PL",
    "Marketplace",
    "Region",
    "MAP_Price",
    "LPP",
    "Advertised_price",
]
OPTIONAL_COLUMNS = ["Category", "Sub_category", "Season", "Promotional_price", "Screenshot", "Live_link"]


def clean_text(value: Any, default: str = "Not available") -> str:
    """Return a trimmed display value, treating null-like strings as missing."""
    if value is None or pd.isna(value):
        return default
    text_value = str(value).strip()
    if text_value.casefold() in {"", "nan", "none", "null", "nat", "<na>"}:
        return default
    return text_value


def normalise_column(name: str) -> str:
    """Normalize a column header for case/space/punctuation-insensitive matching."""
    return re.sub(r"[^a-z0-9]", "", str(name).casefold())


def standardise_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Match CSV/MySQL headers to the expected names without changing values."""
    alias_map = {
        "violationtype": "Violation_Type",
        "violationdate": "Violation_date",
        "homologatedname": "homologated_name",
        "sellername": "seller_name",
        "sku": "SKU",
        "pl": "PL",
        "marketplace": "Marketplace",
        "region": "Region",
        "mapprice": "MAP_Price",
        "map": "MAP_Price",
        "lpp": "LPP",
        "advertisedprice": "Advertised_price",
        "category": "Category",
        "subcategory": "Sub_category",
        "season": "Season",
        "promotionalprice": "Promotional_price",
        "promotion": "Promotional_price",
        "screenshot": "Screenshot",
        "livelink": "Live_link",
    }
    rename = {}
    for col in df.columns:
        norm = normalise_column(col)
        if norm in alias_map:
            rename[col] = alias_map[norm]
    df = df.rename(columns=rename).copy()
    # Protect against duplicate headers that normalize to the same canonical name.
    df = df.loc[:, ~df.columns.duplicated()]

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(
            "violation_table is missing required columns: " + ", ".join(missing)
            + "\nColumns returned by MySQL: " + ", ".join(map(str, df.columns))
        )
    for col in OPTIONAL_COLUMNS:
        if col not in df.columns:
            df[col] = pd.NA
    return df


def safe_filename(value: str, max_len: int = 75) -> str:
    """Make a seller name safe for use in a Windows/macOS/Linux filename."""
    value = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", value)
    value = re.sub(r"\s+", "_", value.strip())
    value = re.sub(r"_+", "_", value).strip("._ ")
    return (value or "Unknown_Seller")[:max_len]


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=55, start=60, bottom=55, end=60) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for side, value in [("top", top), ("start", start), ("bottom", bottom), ("end", end)]:
        element = tc_mar.find(qn(f"w:{side}"))
        if element is None:
            element = OxmlElement(f"w:{side}")
            tc_mar.append(element)
        element.set(qn("w:w"), str(value))
        element.set(qn("w:type"), "dxa")


def set_table_borders(table, color=BORDER) -> None:
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        element = borders.find(qn(f"w:{side}"))
        if element is None:
            element = OxmlElement(f"w:{side}")
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "4")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def repeat_header_row(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_cell_text(cell, value: str, bold=False, color="222222", size=7.4) -> None:
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.space_before = Pt(0)
    run = paragraph.add_run(str(value))
    run.bold = bold
    run.font.name = "Aptos"
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor.from_string(color)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    set_cell_margins(cell)


def money(value: Any) -> str:
    try:
        if pd.isna(value) or str(value).strip() == "":
            return "—"
        number = float(value)
        return f"₹{number:,.2f}"
    except (TypeError, ValueError):
        return "—"


def short_date(value: Any) -> str:
    parsed = pd.to_datetime(value, errors="coerce")
    if pd.isna(parsed):
        return "Not available"
    return parsed.strftime("%d %b %Y")


def add_notice(doc: Document, message: str) -> None:
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    set_cell_text(cell, message, bold=True, color=RED, size=8)
    set_cell_shading(cell, "FCEEEE")
    set_table_borders(table, "E7C4C4")
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(1)


def add_kv_table(doc: Document, rows: list[tuple[str, str]]) -> None:
    table = doc.add_table(rows=0, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.columns[0].width = Inches(1.65)
    table.columns[1].width = Inches(5.7)
    for index, (label, value) in enumerate(rows):
        cells = table.add_row().cells
        cells[0].width = Inches(1.65)
        cells[1].width = Inches(5.7)
        set_cell_text(cells[0], label, bold=True, color=NAVY, size=8.2)
        set_cell_shading(cells[0], BLUE_LIGHT)
        set_cell_text(cells[1], value, size=8.3)
        if index % 2:
            set_cell_shading(cells[1], PALE)
    set_table_borders(table)


def add_violation_details(doc: Document, seller_rows: pd.DataFrame) -> None:
    """Add a compact, multi-page table listing all source violations for a seller."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run("Recorded violation details")
    r.bold = True
    r.font.size = Pt(10.5)
    r.font.color.rgb = RGBColor.from_string(NAVY)

    headers = ["Date", "Violation type", "SKU / PL", "Marketplace / Region", "MAP / LPP (INR)", "Advertised (INR)", "Promo threshold (INR)", "Listing link"]
    widths = [0.62, 0.78, 0.80, 1.00, 0.92, 0.85, 0.98, 0.82]
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for i, (header, width) in enumerate(zip(headers, widths)):
        table.columns[i].width = Inches(width)
        cell = table.rows[0].cells[i]
        cell.width = Inches(width)
        set_cell_text(cell, header, bold=True, color="FFFFFF", size=6.8)
        set_cell_shading(cell, NAVY)
    repeat_header_row(table.rows[0])

    for row_index, (_, row) in enumerate(seller_rows.iterrows()):
        promotion_discount = pd.to_numeric(pd.Series([row.get("Promotional_price")]), errors="coerce").iloc[0]
        map_price = pd.to_numeric(pd.Series([row.get("MAP_Price")]), errors="coerce").iloc[0]
        promo_threshold = map_price - promotion_discount if pd.notna(map_price) and pd.notna(promotion_discount) and clean_text(row.get("Season"), "") else None
        sku_pl = f"{clean_text(row.get('SKU'))}\n{clean_text(row.get('PL'))}"
        market_region = f"{clean_text(row.get('Marketplace'))}\n{clean_text(row.get('Region'))}"
        map_lpp = f"{money(row.get('MAP_Price'))}\n{money(row.get('LPP'))}"
        live_link = clean_text(row.get("Live_link"), "")
        # Do not manufacture links: show only source URLs that exist.
        if live_link and live_link.casefold() not in {"not available", "n/a"}:
            if len(live_link) > 36:
                link_display = live_link[:33] + "..."
            else:
                link_display = live_link
        else:
            link_display = "Unavailable"
        values = [
            short_date(row.get("Violation_date")),
            clean_text(row.get("Violation_Type")),
            sku_pl,
            market_region,
            map_lpp,
            money(row.get("Advertised_price")),
            money(promo_threshold),
            link_display,
        ]
        cells = table.add_row().cells
        for i, (value, width) in enumerate(zip(values, widths)):
            cells[i].width = Inches(width)
            set_cell_text(cells[i], value, size=6.8)
            if row_index % 2:
                set_cell_shading(cells[i], PALE)
        # Keep each individual row together when Word paginates.
        tr_pr = table.rows[-1]._tr.get_or_add_trPr()
        tr_cant_split = OxmlElement("w:cantSplit")
        tr_pr.append(tr_cant_split)
    set_table_borders(table)

    missing_links = seller_rows["Live_link"].apply(lambda x: clean_text(x, "") == "").sum()
    missing_screenshots = seller_rows["Screenshot"].apply(lambda x: clean_text(x, "") == "").sum()
    if missing_links or missing_screenshots:
        note = doc.add_paragraph()
        note.paragraph_format.space_before = Pt(4)
        note.paragraph_format.space_after = Pt(3)
        run = note.add_run(
            f"Evidence note: {missing_links} record(s) have no live link and {missing_screenshots} record(s) have no screenshot in the source table. "
            "Please verify current listings and supporting evidence before sending this draft."
        )
        run.italic = True
        run.font.size = Pt(7.5)
        run.font.color.rgb = RGBColor.from_string(GRAY)


def create_letter(seller_rows: pd.DataFrame, recipient_name: str, output_path: Path) -> None:
    """Create one review-ready draft letter containing all rows for one recipient."""
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.5)
    section.bottom_margin = Inches(0.55)
    section.left_margin = Inches(0.55)
    section.right_margin = Inches(0.55)
    section.header_distance = Inches(0.25)
    section.footer_distance = Inches(0.25)

    normal = doc.styles["Normal"]
    normal.font.name = "Aptos"
    normal.font.size = Pt(8.8)
    normal.font.color.rgb = RGBColor.from_string("222222")
    normal.paragraph_format.space_after = Pt(4)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(1)
    run = title.add_run("MAP COMPLIANCE NOTICE")
    run.bold = True
    run.font.name = "Aptos Display"
    run.font.size = Pt(18)
    run.font.color.rgb = RGBColor.from_string(NAVY)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.space_after = Pt(7)
    run = subtitle.add_run("Draft warning letter generated from MAP monitoring records")
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor.from_string(GRAY)

    add_notice(doc, "DRAFT — FOR REVIEW ONLY. Verify recipient, pricing policy, violation records and evidence before sending.")

    aliases = sorted({clean_text(v, "") for v in seller_rows["seller_name"] if clean_text(v, "")})
    marketplaces = sorted({
        f"{clean_text(market, '')} / {clean_text(region, '')}"
        for market, region in zip(seller_rows["Marketplace"], seller_rows["Region"])
    })
    dates = pd.to_datetime(seller_rows["Violation_date"], errors="coerce").dropna()
    date_range = "Not available" if dates.empty else f"{dates.min():%d %b %Y} to {dates.max():%d %b %Y}"
    types = Counter(seller_rows["Violation_Type"].apply(lambda x: clean_text(x)))
    type_summary = "; ".join(f"{kind}: {count}" for kind, count in sorted(types.items()))

    add_kv_table(doc, [
        ("Issue date", date.today().strftime("%d %B %Y")),
        ("To", recipient_name),
        ("Marketplace seller names", "; ".join(aliases[:12]) + (f"; and {len(aliases)-12} more" if len(aliases) > 12 else "")),
        ("Marketplace / region", "; ".join(marketplaces[:10]) + (f"; and {len(marketplaces)-10} more" if len(marketplaces) > 10 else "")),
        ("Observation period", date_range),
        ("Violation counts", type_summary),
        ("Total recorded observations", f"{len(seller_rows):,}"),
    ])

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(4)
    p.add_run(f"Dear {recipient_name} team,")

    p = doc.add_paragraph(
        "Our MAP compliance monitoring records contain the price observations listed in this draft for the seller name(s) and marketplaces shown above. "
        "The observations were flagged by the project's current price-checking rules. Please review the details, confirm that the records and applicable policy are correct, "
        "and take the appropriate corrective action where required. If any record is inaccurate, please provide the relevant listing details for verification."
    )
    p.paragraph_format.space_after = Pt(4)

    add_violation_details(doc, seller_rows)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run("Requested action")
    r.bold = True
    r.font.color.rgb = RGBColor.from_string(NAVY)
    doc.add_paragraph(
        "Please review the recorded listings and ensure prices comply with the applicable MAP/LPP and approved promotional pricing rules. "
        "Confirm the outcome of your review, or share evidence if you believe a recorded observation is incorrect."
    )
    doc.add_paragraph("Thank you for your attention to this matter.")
    doc.add_paragraph("Regards,\nMAP Compliance Team\n[Company / Contact details]")

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.paragraph_format.space_before = Pt(2)
    run = footer.add_run("MAP Compliance Project | Draft for internal review — not automatically sent")
    run.font.size = Pt(7)
    run.font.color.rgb = RGBColor.from_string(GRAY)

    doc.core_properties.title = f"MAP Violation Notice - {recipient_name}"
    doc.core_properties.subject = "Draft warning notice generated from the MAP compliance project database"
    doc.core_properties.author = "MAP Compliance Project"
    doc.save(output_path)


def make_group_key(row: pd.Series) -> str:
    """Group by canonical seller name, falling back to marketplace seller name."""
    canonical = clean_text(row.get("homologated_name"), "")
    if canonical:
        return canonical
    seller = clean_text(row.get("seller_name"), "")
    return seller or "Unknown Seller"


def fetch_violations(engine) -> pd.DataFrame:
    df = pd.read_sql_query(text("SELECT * FROM violation_table"), engine)
    if df.empty:
        raise ValueError("violation_table returned zero rows. No letters were generated.")
    df = standardise_columns(df)

    df["Violation_date"] = pd.to_datetime(df["Violation_date"], errors="coerce")
    for col in ["MAP_Price", "LPP", "Advertised_price", "Promotional_price"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # The Violation Table should contain only violation records; exclude only explicitly compliant rows.
    compliant_mask = df["Violation_Type"].astype("string").str.strip().str.casefold().eq("no violation")
    if compliant_mask.fillna(False).any():
        df = df.loc[~compliant_mask.fillna(False)].copy()

    # Rows without a violation date cannot be used in a warning letter; stop rather than silently discard them.
    if df["Violation_date"].isna().any():
        bad = int(df["Violation_date"].isna().sum())
        raise ValueError(f"{bad} violation row(s) have no valid Violation_date. Fix these before generating letters.")
    if df.empty:
        raise ValueError("No violation records remain after removing explicitly compliant rows.")

    df["_recipient_key"] = df.apply(make_group_key, axis=1)
    df = df.sort_values(["_recipient_key", "Violation_date", "SKU"], ascending=[True, False, True])
    return df


def generate_letters(df: pd.DataFrame, output_dir: Path) -> tuple[pd.DataFrame, Path]:
    """Generate per-seller DOCX files, a manifest CSV, README and ZIP archive."""
    output_dir.mkdir(parents=True, exist_ok=False)
    letters_dir = output_dir / "letters"
    letters_dir.mkdir()

    manifest_rows = []
    grouped = list(df.groupby("_recipient_key", dropna=False, sort=True))
    total_violations = len(df)

    for number, (recipient, group) in enumerate(grouped, start=1):
        recipient_name = clean_text(recipient, "Unknown Seller")
        filename = f"{number:04d}_{safe_filename(recipient_name)}_MAP_Notice.docx"
        output_path = letters_dir / filename
        create_letter(group, recipient_name, output_path)

        type_counts = Counter(group["Violation_Type"].apply(lambda x: clean_text(x)))
        dates = pd.to_datetime(group["Violation_date"], errors="coerce").dropna()
        aliases = sorted({clean_text(x, "") for x in group["seller_name"] if clean_text(x, "")})
        marketplaces = sorted({clean_text(x, "") for x in group["Marketplace"] if clean_text(x, "")})
        manifest_rows.append({
            "letter_number": number,
            "recipient_homologated_name": recipient_name,
            "marketplace_seller_names": " | ".join(aliases),
            "marketplaces": " | ".join(marketplaces),
            "violation_records_in_letter": len(group),
            "lpp_violation_count": type_counts.get("LPP violation", 0),
            "promotional_violation_count": type_counts.get("Promotional violation", 0),
            "both_violation_count": type_counts.get("Both", 0),
            "observation_start": dates.min().strftime("%Y-%m-%d") if not dates.empty else "",
            "observation_end": dates.max().strftime("%Y-%m-%d") if not dates.empty else "",
            "docx_file": str(Path("letters") / filename),
        })

        if number % 100 == 0 or number == len(grouped):
            print(f"Generated {number:,} of {len(grouped):,} seller letters...")

    manifest = pd.DataFrame(manifest_rows)
    manifest_path = output_dir / "letter_manifest.csv"
    manifest.to_csv(manifest_path, index=False, encoding="utf-8-sig")

    summary_path = output_dir / "README.txt"
    with summary_path.open("w", encoding="utf-8") as f:
        f.write("MAP VIOLATION LETTER GENERATION SUMMARY\n")
        f.write("========================================\n\n")
        f.write(f"Database table: map_compliance.violation_table\n")
        f.write(f"Generation date: {date.today():%Y-%m-%d}\n")
        f.write(f"Violation records included: {total_violations:,}\n")
        f.write(f"Unique recipients / letters generated: {len(grouped):,}\n")
        f.write(f"Word documents folder: letters/\n")
        f.write(f"Recipient index: letter_manifest.csv\n\n")
        f.write("Grouping rule: one document per homologated seller name; marketplace seller-name variations mapped to the same homologated name are grouped into the same letter.\n")
        f.write("Each letter includes all violation records available for that seller in the source violation_table. Repeated observations are preserved.\n")
        f.write("These are drafts only. The script does not email or send letters. A human reviewer must confirm recipient identity, applicable rules, and evidence before sending.\n")
        f.write("Missing live links/screenshots remain identified as unavailable in the source data and should be checked before sending.\n")

    zip_path = output_dir.parent / f"{output_dir.name}.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in output_dir.rglob("*"):
            if path.is_file():
                zf.write(path, arcname=str(Path(output_dir.name) / path.relative_to(output_dir)))

    return manifest, zip_path


def main() -> None:
    print("MAP Compliance — automatic draft letter generation")
    print("This reads map_compliance.violation_table and creates one DOCX per canonical seller.")
    print("Letters are drafts only and will not be emailed or sent.\n")

    username = input("MySQL username [root]: ").strip() or "root"
    password = getpass("MySQL password: ")
    host = input("MySQL host [localhost]: ").strip() or "localhost"
    port_text = input("MySQL port [3306]: ").strip() or "3306"
    try:
        port = int(port_text)
    except ValueError as exc:
        raise ValueError("MySQL port must be a number, for example 3306.") from exc

    engine = create_engine(URL.create(
        "mysql+pymysql",
        username=username,
        password=password,
        host=host,
        port=port,
        database="map_compliance",
        query={"charset": "utf8mb4"},
    ), pool_pre_ping=True)

    try:
        # Test connectivity and verify the project table exists before generating anything.
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
            database_count = conn.execute(text("SELECT COUNT(*) FROM violation_table")).scalar_one()
        print(f"Connected to map_compliance. Rows in violation_table: {database_count:,}")
        df = fetch_violations(engine)
        print(f"Violation rows to include: {len(df):,}")
        print(f"Unique recipients (by homologated seller): {df['_recipient_key'].nunique():,}")

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = Path.cwd() / f"MAP_Violation_Letters_{timestamp}"
        manifest, zip_path = generate_letters(df, output_dir)
        print("\nDONE")
        print(f"Letters generated: {len(manifest):,}")
        print(f"Violation records included: {int(manifest['violation_records_in_letter'].sum()):,}")
        print(f"Output folder: {output_dir}")
        print(f"ZIP archive: {zip_path}")
        print(f"Manifest: {output_dir / 'letter_manifest.csv'}")
        print("\nPlease review the drafts and recipient list before sending. Nothing was emailed or sent.")
    finally:
        engine.dispose()


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"\nERROR: {error}", file=sys.stderr)
        print("No warning letters were sent. Check the message above and retry after fixing the issue.", file=sys.stderr)
        raise
