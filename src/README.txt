MAP Compliance Project — Automatic Violation Letter Generation
============================================================

WHAT THIS SCRIPT DOES
---------------------
- Connects to your local MySQL database: map_compliance.
- Reads records from violation_table.
- Groups records by homologated_name (canonical seller name). If that is missing,
  it falls back to seller_name.
- Generates one draft Word letter (.docx) per unique recipient.
- Includes every violation record available for that recipient in the letter.
- Produces letter_manifest.csv so you can trace each letter to the record count,
  recipient, marketplaces, violation counts and dates.
- Creates a ZIP archive containing all letters, the manifest and README.

IMPORTANT
---------
The script creates drafts only. It does NOT email or send any notice. Review the
recipient, data, legal/policy wording, and evidence before sending. Missing links
and screenshots are reported as unavailable; the script does not invent them.

HOW TO RUN (WINDOWS / JUPYTER NOTEBOOK)
---------------------------------------
1. Download generate_all_map_violation_letters.py from this chat.
2. Put the downloaded .py file in the folder where you run your Jupyter notebook.
3. In a notebook cell, install the required packages:

   %pip install pandas sqlalchemy pymysql python-docx

4. In a new notebook cell, run:

   %run generate_all_map_violation_letters.py

5. Enter your MySQL username, password, host and port when prompted. Defaults are
   username root, host localhost, and port 3306. Enter the same settings you use
   for MySQL Workbench. Your password is hidden while you type and is not written
   into the generated files.

6. Wait while letters are generated. The script prints progress every 100 letters
   and reports the final number of letters and violation records included.

OUTPUT
------
The script creates a new dated folder named similar to:
  MAP_Violation_Letters_20261010_123456/

Inside it:
  letters/             One DOCX draft per seller.
  letter_manifest.csv  Index of recipients and counts per letter.
  README.txt           Summary and review cautions.

A ZIP archive with the same dated name is saved next to that folder.

GROUPING RULE
-------------
One letter per homologated (canonical) seller name. Marketplace seller-name
variations that map to the same homologated name are grouped into one letter.
All source violation observations for that seller are retained in their letter,
including repeat observations on different collection dates.
