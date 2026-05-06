================================================================
  EVENTS BOOKING SYSTEM — SQL Server Setup Guide
================================================================

YOU HAVE: SQL Server Management Studio 2022 (SSMS)
          So we use pyodbc (NOT mysql-connector)

STEP 1 — Install ODBC Driver for SQL Server
  Download from Microsoft:
  https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server
  Install "ODBC Driver 17 for SQL Server"

STEP 2 — Import the database in SSMS
  1. Open SQL Server Management Studio
  2. Click File → Open → File
  3. Select dbsassignment.sql
  4. Click Execute (F5)
  5. You should see "EventsBookingdb" in Object Explorer

STEP 3 — Install Python package
  pip install pyodbc flask

STEP 4 — Run the app
  python app.py

STEP 5 — Open browser
  http://127.0.0.1:5000

================================================================
  IF YOU GET CONNECTION ERROR:
================================================================
  The app uses Windows Authentication (no password needed).
  Make sure SQL Server service is running:
  1. Press Windows + R
  2. Type: services.msc
  3. Find "SQL Server (MSSQLSERVER)" or "SQL Server (SQLEXPRESS)"
  4. Right-click → Start
================================================================
