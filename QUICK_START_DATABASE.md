# Quick Start - Build Loan Database

## What This Does

Downloads loan data from Provenance blockchain and loads it into SQLite database with proper joins.

**No CSV needed!** Everything comes directly from blockchain APIs.

---

## 3-Step Process

### Step 1: Install Dependencies (10 seconds)
```bash
pip install requests
```

That's it! SQLite is built into Python.

### Step 2: Build Database (5-30 minutes)
```bash
python build_provenance_database.py
```

**Choose an option:**
- **Option 1**: Full database (all markers) - Takes 10-30 minutes
- **Option 2**: Sample (100 markers) - Takes 2-5 minutes (recommended for testing)

**What happens:**
1. Downloads markers from blockchain ✅
2. Filters for markers with NAV data ✅
3. Saves to SQLite ✅
4. Downloads blocks for timestamps ✅
5. Creates indexes and views ✅

**Output:** `provenance_loans.db` file

### Step 3: Query Database (instant)
```bash
python query_provenance_db.py
```

**Interactive menu:**
- View all markers
- Top markers by value
- Daily totals
- Export to CSV
- Run custom SQL

---

## Example Output

### Total Value by Date
```
================================================================================
Total NAV Value by Date (Last 30 Days)
================================================================================
date       | unique_markers | nav_updates | total_value_usd | avg_value_usd
---------------------------------------------------------------------------
2024-10-23 | 45            | 7538        | 5200000000.00  | 690000.50
2024-10-22 | 43            | 6892        | 4980000000.00  | 722500.75
...
```

### Top Markers by Value
```
================================================================================
Top 10 Markers by Value
================================================================================
marker_denom        | max_value_usd  | latest_update | nav_count
------------------------------------------------------------------------
figure.heloc.pool  | 500000000.00   | 2024-10-23   | 45
acme.loan.mbs      | 350000000.00   | 2024-10-22   | 23
...
```

---

## Database Schema

### Tables Created
1. **markers** - Marker (loan pool) details
2. **nav_updates** - NAV values with block heights
3. **blocks** - Block timestamps
4. **nav_with_dates** (view) - Everything joined together!

### Pre-Joined View
```sql
SELECT * FROM nav_with_dates;
```

Returns:
- marker_denom
- price_usd
- volume
- **total_value_usd** ← The money amount!
- update_date ← The date!
- update_time ← Exact timestamp
- marker_type
- status

**Everything you need in one query!**

---

## Quick Queries

### Open database
```bash
sqlite3 provenance_loans.db
```

### Show all markers
```sql
SELECT denom FROM markers;
```

### Total value on specific date
```sql
SELECT
    update_date,
    SUM(total_value_usd) as total_value
FROM nav_with_dates
WHERE update_date = '2024-10-23';
```

### Export to CSV
```sql
.mode csv
.output daily_totals.csv
SELECT * FROM nav_with_dates;
.quit
```

---

## Common Questions

**Q: How long does it take?**
- Sample (100 markers): 2-5 minutes
- Full database: 10-30 minutes

**Q: Can I stop and resume?**
- Yes! The script tracks what's downloaded and skips existing data

**Q: Do I need the CLI tool?**
- No! Just Python with requests library

**Q: Where's the data stored?**
- `provenance_loans.db` file in current directory

**Q: Can I query with Excel/Tableau?**
- Yes! SQLite databases can be opened by many tools

**Q: How do I update the data?**
- Just run `build_provenance_database.py` again - it adds new data automatically

---

## Next Commands

### View summary
```bash
python query_provenance_db.py
# Choose option 9
```

### Export to CSV
```bash
python query_provenance_db.py
# Choose option 11
```

### Open in GUI
```bash
# Download DB Browser: https://sqlitebrowser.org/
# Then open provenance_loans.db
```

### Query with Python
```python
import sqlite3

conn = sqlite3.connect('provenance_loans.db')
cursor = conn.cursor()

cursor.execute("SELECT COUNT(*) FROM markers")
print(f"Total markers: {cursor.fetchone()[0]}")

conn.close()
```

---

## Sample vs. Full Database

| Feature | Sample (100 markers) | Full Database |
|---------|---------------------|---------------|
| Time | 2-5 minutes | 10-30 minutes |
| Markers | ~100 | All (varies) |
| NAV records | Hundreds | Thousands |
| Blocks | Hundreds | Thousands |
| Best for | Testing, learning | Production, analysis |

**Recommendation:** Start with sample, then run full when ready.

---

## What You Get

✅ **Complete loan data** from blockchain
✅ **Joined with timestamps** (no manual work!)
✅ **Ready to query** with SQL
✅ **Easy to export** to CSV/Excel
✅ **Resumable** (doesn't re-download)
✅ **Fast queries** (indexed properly)

---

## Files Created

1. **provenance_loans.db** - SQLite database (main output)
2. **markers.csv** - Optional exports
3. **value_by_date.csv** - Optional exports
4. **top_markers.csv** - Optional exports

---

## Troubleshooting

**"No module named 'requests'"**
```bash
pip install requests
```

**"database is locked"**
- Close other programs accessing the database
- Or copy database first: `cp provenance_loans.db backup.db`

**"API timeout"**
- Wait a minute and try again
- The script will resume where it left off

**"No NAV data"**
- Make sure you chose "y" when asked to download blocks
- Or run script again and choose option 1

---

## Ready?

```bash
# Step 1: Build database
python build_provenance_database.py

# Step 2: Query it
python query_provenance_db.py

# Step 3: Profit! 💰
```

**See DATABASE_GUIDE.md for complete documentation and example queries.**
