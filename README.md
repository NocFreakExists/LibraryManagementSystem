# School Library Management System
## Desktop Edition

A modular Python, Tkinter and MySQL application for a school library desk.

## Requirements

- Python 3.10 or newer with Tkinter
- MySQL 8 server and a database account with access to the school_lms database
- mysql-connector-python, installed from requirements.txt

## Setup

1. Extract the project ZIP and open a terminal in the SchoolLibraryPro folder.
2. Run `python -m pip install -r requirements.txt`.
3. Open schema.sql in MySQL Workbench and execute it using an account permitted to create the database and tables.
4. Set the connection values in config.py. The default host is localhost, port 3306, database school_lms. Environment variables LIBRARY_DB_HOST, LIBRARY_DB_PORT, LIBRARY_DB_USER, LIBRARY_DB_PASSWORD and LIBRARY_DB_NAME can override these values. If using another database name, change the CREATE DATABASE and USE statements in schema.sql and demo_data.sql first.
5. Optionally execute demo_data.sql once on the empty database to add fictional demonstration records.
6. Run `python main.py`.

## Daily use

- Dashboard shows inventory totals, active loans, overdue loans, students, recorded unpaid fines and recent circulation.
- Students and Books provide record forms, live searches and add, update and delete actions. Select a row before updating. Records with loan history cannot be deleted.
- Copy condition adjusts damaged and lost quantities for copies outside active loans.
- Issue / Return looks up IDs and displays student and book details. Issue creates a loan. Select a loan to return, renew or record a lost or damaged copy with an optional penalty.
- Reports & Fines includes Issued, Overdue, History, Class No-Dues and Unpaid Fines. Filter by class, section or student. Select an unpaid fine and choose Mark paid to record payment.
- Export table saves the displayed rows as a CSV suitable for Excel. CSV backup exports four data tables to a timestamped folder.

## Policy settings

Edit LOAN_DAYS, GRACE_DAYS, DAILY_FINE, MAX_RENEWALS and the class borrowing limits in config.py. Defaults are 14 days, no grace period, 2.00 per overdue day and one renewal. Classes 1–8 have a two-book limit and classes 9–12 have a three-book limit.

Overdue reports show estimates for active loans. Closing a loan records the final fine. Class No-Dues counts active loans and recorded unpaid fines. Review both before clearance.

## Tests

Run `python -m unittest discover -s tests -v` from the project folder. The nine tests cover the rules module and do not require MySQL. A live database and interactive desktop test remain necessary before school use.

## Project structure

- main.py: central desktop window, navigation and dashboard
- ui_pages.py: forms, tables and desk screens
- catalog.py: student and book operations
- circulation.py: issue, return, renewal and payment operations
- rules.py: borrowing and fine calculations
- reporting.py: dashboard and report queries
- database.py: MySQL connection helpers
- config.py: connection and policy settings
- exports.py: CSV exports and backups
- schema.sql: database structure
- demo_data.sql: optional fictional records
- tests/test_rules.py: automated rule tests

## Limitations

Staff login and administrator-only fine waivers are not implemented. The application assumes a school-managed workstation. Copies are tracked by quantity, not individual physical barcodes. The database server must be available. CSV backups are exports and do not include an automated restore procedure. Catalog searches show up to 1,000 matches. Class promotion is performed by editing student records.

## Project booklet

The included PDF begins with the acknowledgement. To regenerate it from the current source files, run:

```text
python tools/make_booklet.py --output MyBooklet.pdf
```

The booklet includes the project explanation, diagrams, test summary and source listings. Review the acknowledgement with your teacher before submission. The example desk session is illustrative.
