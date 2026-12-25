MAP Compliance Project — Automatic Draft Violation Letter Generation
====================================================================

WHAT THIS SCRIPT DOES
---------------------
- Connects to your local MySQL database: map_compliance.
- Reads records from violation_table.
- Groups records by homologated_name (canonical seller name). If that is missing,
  it falls back to seller_name.
- Generates one draft Word letter (.docx) per unique recipient.
- Includes every violation record available for that recipient in the letter.
- Produces letter_manifest.csv so you can trace each letter to the record count,
  recipient, marketplaces, violation counts, and observation dates.
- Creates a ZIP archive containing all letters, the manifest, and README.txt.

IMPORTANT
---------
The script creates drafts only. It does NOT email or send any notice. Review the
recipient, data, legal/policy wording, and evidence before sending. Missing links
and screenshots are reported as unavailable; the script does not invent them.

HOW TO RUN
----------
The generator script is already included in this repository at:
  src/Python Script - Letter Generator.py

1. Install the required dependencies from the repository root:

   pip install -r requirements.txt

   (Or in a notebook cell: %pip install pandas sqlalchemy pymysql python-docx)

2. Run the script directly from the repository root:

   python "src/Python Script - Letter Generator.py"

   Or open and execute the runner notebook:
     src/Violation Letter Generator.ipynb
   (Works whether Jupyter is launched from the repository root or from src/.)

3. Enter your MySQL username, password, host, and port when prompted. Defaults
   are username root, host localhost, and port 3306. Your password is hidden
   while you type and is not written into any generated files.

4. Wait while letters are generated. The script prints progress and reports the
   final number of letters and violation records included.

OUTPUTS & PUBLIC REPOSITORY EXCLUSION
-------------------------------------
The script creates a new dated folder in the current working directory named
similar to:
  MAP_Violation_Letters_20261010_123456/

Inside it:
  letters/             One DOCX draft per canonical seller.
  letter_manifest.csv  Index of recipients and counts per letter.
  README.txt           Summary and review cautions.

A ZIP archive with the same dated name is saved next to that folder.

All generated outputs (MAP_Violation_Letters_*/, outputs/letters/,
outputs/letter_manifest.csv, and *.zip) are generated locally and intentionally
excluded from public GitHub via .gitignore to protect client-derived records.

GROUPING RULE
-------------
One letter per homologated (canonical) seller name. Marketplace seller-name
variations that map to the same homologated name are grouped into one letter.
All source violation observations for that seller are retained in their letter,
including repeat observations on different collection dates.
