# Provenance Blockchain - Loan Tracking Tools

Complete toolkit for tracking loan originations and values on Provenance Blockchain.

## 🎯 What You Asked For

> "I want to ignore the CSV file and just use the APIs. Write a script that downloads the markers and the blocks and loads them into SQLite and joins them."

**✅ Done!** See the [Database Approach](#database-approach-recommended) below.

---

## Two Approaches

### Database Approach (Recommended!) ⭐

**Downloads blockchain data → SQLite database → Ready to query**

```bash
# 1. Build database
python build_provenance_database.py

# 2. Query it
python query_provenance_db.py

# Result: Complete SQL database with markers, blocks, and NAV joined together!
```

**Why this is better:**
- ✅ Everything in one database
- ✅ Proper joins already done
- ✅ Fast SQL queries
- ✅ Easy to export
- ✅ Works with any SQL tool

**Start here:** [QUICK_START_DATABASE.md](QUICK_START_DATABASE.md)

### Manual API Approach

**Query APIs directly without database**

```bash
python join_nav_with_dates.py
```

**When to use:**
- Quick one-off queries
- Don't want to maintain database
- Only need current data

**Start here:** [SOLUTION_SUMMARY.md](SOLUTION_SUMMARY.md)

---

## Quick Start

### Option 1: Database (Most Powerful)

```bash
# Install
pip install requests

# Build database (5-30 minutes)
python build_provenance_database.py
# Choose option 2 for sample (faster)

# Query
python query_provenance_db.py

# Query with SQL
sqlite3 provenance_loans.db
> SELECT SUM(total_value_usd) FROM nav_with_dates WHERE update_date = '2024-10-23';
```

### Option 2: Direct API Queries

```bash
# Install
pip install requests

# Run interactive query tool
python join_nav_with_dates.py

# Or query markers directly
python query_provenance_nav.py
```

---

## File Guide

### 📊 Database Scripts (NEW!)
- **build_provenance_database.py** - Build SQLite database from blockchain
- **query_provenance_db.py** - Interactive query tool
- **QUICK_START_DATABASE.md** - Database quick start
- **DATABASE_GUIDE.md** - Complete database documentation
- **START_HERE_DATABASE.txt** - Database overview

### 📡 API Query Scripts
- **join_nav_with_dates.py** - Query NAV with timestamps
- **query_provenance_nav.py** - Query markers and NAV
- **curl_examples.sh** - Curl examples

### 📖 Documentation
- **README.md** - This file
- **SOLUTION_SUMMARY.md** - Complete solution overview
- **REST_API_REFERENCE.md** - All 224+ REST endpoints
- **TRANSACTION_API_GUIDE.md** - Block and transaction APIs
- **README_NAV_TRACKING.md** - NAV API guide
- **QUICK_START.md** - 5-minute curl tutorial
- **START_HERE.txt** - Original overview

---

## What's in the Database

### Tables
1. **markers** - Loan pools with details
2. **nav_updates** - NAV values with block heights
3. **blocks** - Block timestamps

### Pre-Joined View
```sql
SELECT * FROM nav_with_dates;
```

Contains:
- marker_denom (loan pool name)
- price_usd (price per unit)
- volume_num (number of units)
- **total_value_usd** (dollar value!)
- **update_date** (the date!)
- update_time (timestamp)
- marker_type
- status

### Example Queries

**Total value by date:**
```sql
SELECT update_date, SUM(total_value_usd) as total
FROM nav_with_dates
GROUP BY update_date
ORDER BY update_date DESC;
```

**Top 10 markers:**
```sql
SELECT marker_denom, MAX(total_value_usd) as max_value
FROM nav_with_dates
GROUP BY marker_denom
ORDER BY max_value DESC
LIMIT 10;
```

**Daily aggregation:**
```sql
SELECT
    update_date,
    COUNT(DISTINCT marker_denom) as markers,
    SUM(total_value_usd) as total_value
FROM nav_with_dates
WHERE update_date >= '2024-10-01'
GROUP BY update_date;
```

---

## Workflow Comparison

### CSV + Manual Queries (Your Original Data)
```
CSV File → Shows counts
  ↓
Manual API queries → Get values
  ↓
Manual joining → Combine data
  ↓
Analysis
```

### Database Approach (This Solution)
```
APIs → SQLite Database (auto-joined)
  ↓
SQL Queries → Instant results
  ↓
Export to CSV/Excel
```

---

## Key Concepts

### Marker vs Block
- **Marker** = Loan pool (the asset with NAV value)
- **Block** = Time container (the timestamp)
- **Join them** = Value + Date together!

### NAV (Net Asset Value)
- The dollar value of a marker
- Updated via transactions
- Stored with block height (for timestamps)

### Database Schema
```
markers (loan pools)
   ↓
nav_updates (values with block heights)
   ↓
blocks (timestamps)
   ↓
nav_with_dates VIEW (everything joined!)
```

---

## Examples

### Track Total Value Over Time
```python
import sqlite3
import pandas as pd

conn = sqlite3.connect('provenance_loans.db')

query = """
    SELECT
        update_date,
        SUM(total_value_usd) as total_value
    FROM nav_with_dates
    GROUP BY update_date
    ORDER BY update_date
"""

df = pd.read_sql_query(query, conn)
print(df)

# Export
df.to_csv('daily_totals.csv', index=False)
```

### Find Loan Markers
```sql
SELECT DISTINCT marker_denom
FROM markers
WHERE marker_denom LIKE '%loan%'
   OR marker_denom LIKE '%pool%'
   OR marker_denom LIKE '%mbs%';
```

### Monthly Report
```sql
SELECT
    strftime('%Y-%m', update_date) as month,
    COUNT(DISTINCT marker_denom) as unique_markers,
    COUNT(*) as nav_updates,
    SUM(total_value_usd) as total_value,
    AVG(total_value_usd) as avg_value
FROM nav_with_dates
WHERE update_date IS NOT NULL
GROUP BY month
ORDER BY month DESC;
```

---

## Requirements

- Python 3.7+
- `requests` library (`pip install requests`)
- SQLite (built into Python)

---

## Performance

### Sample Database (100 markers)
- Build time: 2-5 minutes
- Database size: ~5-10 MB
- Good for: Testing, learning

### Full Database (all markers)
- Build time: 10-30 minutes
- Database size: ~50-200 MB
- Good for: Production, analysis

### Resumable
- Script tracks what's downloaded
- Can stop and resume anytime
- Only downloads new data

---

## Export Options

### From Query Script
```bash
python query_provenance_db.py
# Choose option 11 (export)
```

### From SQLite CLI
```bash
sqlite3 provenance_loans.db
.mode csv
.output markers.csv
SELECT * FROM markers;
.quit
```

### From Python
```python
import sqlite3
import csv

conn = sqlite3.connect('provenance_loans.db')
cursor = conn.cursor()
cursor.execute("SELECT * FROM nav_with_dates")

with open('export.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow([d[0] for d in cursor.description])
    writer.writerows(cursor.fetchall())
```

---

## Tools You Can Use

- **Command Line**: `sqlite3 provenance_loans.db`
- **Python**: `import sqlite3`
- **DB Browser**: https://sqlitebrowser.org/
- **DBeaver**: https://dbeaver.io/
- **Excel**: Open exported CSVs
- **Tableau**: Connect to SQLite
- **Power BI**: Import SQLite data

---

## Next Steps

1. ✅ Read [QUICK_START_DATABASE.md](QUICK_START_DATABASE.md)
2. ✅ Run `python build_provenance_database.py`
3. ✅ Run `python query_provenance_db.py`
4. ✅ Export data for your analysis
5. ✅ Set up automated updates (cron/scheduler)

---

## Documentation

- **Quick Start**: [QUICK_START_DATABASE.md](QUICK_START_DATABASE.md)
- **Full Guide**: [DATABASE_GUIDE.md](DATABASE_GUIDE.md)
- **API Reference**: [REST_API_REFERENCE.md](REST_API_REFERENCE.md)
- **Solution Overview**: [SOLUTION_SUMMARY.md](SOLUTION_SUMMARY.md)

---

## Support

- **GitHub Issues**: (your repo)
- **Provenance Docs**: https://developer.provenance.io
- **Swagger API**: https://api.provenance.io/swagger/

---

**You asked for a script that downloads markers and blocks, loads them into SQLite, and joins them. That's exactly what `build_provenance_database.py` does!** 🎉

Run it now:
```bash
python build_provenance_database.py
```
