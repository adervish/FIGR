# Provenance Blockchain Database Guide

## Overview

Download Provenance blockchain data (markers, blocks, NAV) and store it in SQLite for easy querying and analysis.

**No CSV needed!** Everything comes directly from the blockchain APIs.

---

## Quick Start

### Step 1: Build the Database
```bash
python build_provenance_database.py
```

**What it does:**
1. Downloads all markers from blockchain
2. Filters for markers with NAV data
3. Stores markers and NAV in SQLite
4. Downloads blocks to get timestamps
5. Creates indexed tables and views

**Options:**
- Full database: All markers (may take 10-30 minutes)
- Sample database: First 100 markers (faster, for testing)

### Step 2: Query the Database
```bash
python query_provenance_db.py
```

**Interactive menu with:**
- Pre-built queries (top markers, daily totals, etc.)
- Custom SQL query mode
- Export to CSV
- Summary statistics

---

## Database Schema

### Tables

#### `markers`
Marker (loan pool) details
```sql
CREATE TABLE markers (
    denom TEXT PRIMARY KEY,           -- Marker name (e.g., "myloan.pool")
    base_denom TEXT,
    marker_type TEXT,                 -- RESTRICTED, COIN, etc.
    status TEXT,                      -- ACTIVE, FINALIZED, etc.
    supply TEXT,
    total_supply TEXT,
    allow_governance_control INTEGER,
    allow_forced_transfer INTEGER,
    created_at TIMESTAMP
);
```

#### `nav_updates`
NAV (Net Asset Value) updates with block heights
```sql
CREATE TABLE nav_updates (
    id INTEGER PRIMARY KEY,
    marker_denom TEXT,                -- References markers(denom)
    price_amount TEXT,                -- Price in smallest unit
    price_denom TEXT,                 -- Usually "usd"
    volume TEXT,                      -- Number of units
    update_block_height INTEGER,      -- Block where NAV was set
    created_at TIMESTAMP,
    FOREIGN KEY (marker_denom) REFERENCES markers(denom)
);
```

#### `blocks`
Block timestamps
```sql
CREATE TABLE blocks (
    height INTEGER PRIMARY KEY,       -- Block number
    time TIMESTAMP,                   -- When block was created
    chain_id TEXT,                    -- pio-mainnet-1
    num_txs INTEGER,                  -- Number of transactions
    proposer_address TEXT,
    created_at TIMESTAMP
);
```

### View: `nav_with_dates`
Pre-joined view combining all three tables

```sql
CREATE VIEW nav_with_dates AS
SELECT
    n.id,
    n.marker_denom,
    n.price_amount,
    n.price_denom,
    n.volume,
    CAST(n.price_amount AS REAL) / 1000000.0 AS price_usd,
    CAST(n.volume AS REAL) AS volume_num,
    (CAST(n.price_amount AS REAL) / 1000000.0) * CAST(n.volume AS REAL) AS total_value_usd,
    n.update_block_height,
    b.time AS update_time,
    DATE(b.time) AS update_date,
    m.marker_type,
    m.status
FROM nav_updates n
LEFT JOIN blocks b ON n.update_block_height = b.height
LEFT JOIN markers m ON n.marker_denom = m.denom;
```

---

## Example Queries

### 1. Total Value by Date
```sql
SELECT
    update_date,
    COUNT(DISTINCT marker_denom) as unique_markers,
    SUM(total_value_usd) as total_value
FROM nav_with_dates
WHERE update_date IS NOT NULL
GROUP BY update_date
ORDER BY update_date DESC;
```

### 2. Top Markers by Value
```sql
SELECT
    marker_denom,
    MAX(total_value_usd) as max_value,
    MAX(update_date) as latest_update
FROM nav_with_dates
GROUP BY marker_denom
ORDER BY max_value DESC
LIMIT 10;
```

### 3. NAV History for Specific Marker
```sql
SELECT
    update_date,
    update_time,
    price_usd,
    volume_num,
    total_value_usd
FROM nav_with_dates
WHERE marker_denom = 'your.marker.denom'
ORDER BY update_block_height DESC;
```

### 4. Monthly Aggregation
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

### 5. NAV Updates on Specific Date
```sql
SELECT
    marker_denom,
    update_time,
    total_value_usd,
    update_block_height
FROM nav_with_dates
WHERE update_date = '2024-10-23'
ORDER BY total_value_usd DESC;
```

### 6. Find Markers with Pattern
```sql
SELECT DISTINCT marker_denom
FROM markers
WHERE marker_denom LIKE '%loan%'
   OR marker_denom LIKE '%pool%';
```

### 7. Count NAV Updates per Marker
```sql
SELECT
    m.denom,
    COUNT(n.id) as nav_count,
    MAX(b.time) as latest_update
FROM markers m
LEFT JOIN nav_updates n ON m.denom = n.marker_denom
LEFT JOIN blocks b ON n.update_block_height = b.height
GROUP BY m.denom
ORDER BY nav_count DESC;
```

---

## Using SQLite Directly

### Command Line
```bash
# Open database
sqlite3 provenance_loans.db

# List tables
.tables

# Show schema
.schema markers

# Run query
SELECT COUNT(*) FROM markers;

# Export to CSV
.mode csv
.output markers.csv
SELECT * FROM markers;
.quit
```

### Python
```python
import sqlite3

conn = sqlite3.connect('provenance_loans.db')
cursor = conn.cursor()

# Query
cursor.execute("SELECT * FROM nav_with_dates LIMIT 10")
for row in cursor.fetchall():
    print(row)

conn.close()
```

### GUI Tools
- **DB Browser for SQLite**: https://sqlitebrowser.org/
- **DBeaver**: https://dbeaver.io/
- **DataGrip**: https://www.jetbrains.com/datagrip/

---

## Advanced Usage

### Incremental Updates

To add new data without re-downloading everything:

```bash
python build_provenance_database.py
```

The script automatically:
- Skips existing markers
- Skips existing NAV records
- Only downloads new blocks

### Export Specific Query Results

```python
import sqlite3
import csv

conn = sqlite3.connect('provenance_loans.db')
cursor = conn.cursor()

# Your query
query = """
    SELECT * FROM nav_with_dates
    WHERE update_date >= '2024-10-01'
"""

cursor.execute(query)

# Export
with open('october_nav.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow([d[0] for d in cursor.description])  # Header
    writer.writerows(cursor.fetchall())

conn.close()
```

### Join with External Data

```python
import sqlite3
import pandas as pd

# Load your CSV
csv_data = pd.read_csv('your_data.csv')

# Connect to database
conn = sqlite3.connect('provenance_loans.db')

# Load CSV into temp table
csv_data.to_sql('temp_csv', conn, if_exists='replace', index=False)

# Join
query = """
    SELECT
        c.date,
        c.tx_count,
        SUM(n.total_value_usd) as blockchain_value
    FROM temp_csv c
    LEFT JOIN nav_with_dates n ON c.date = n.update_date
    GROUP BY c.date
"""

result = pd.read_sql_query(query, conn)
print(result)

conn.close()
```

---

## Performance Tips

### Indexes
The database includes indexes on:
- `nav_updates.marker_denom`
- `nav_updates.update_block_height`
- `blocks.time`

### Query Optimization

**Use the view for convenience:**
```sql
-- Good: Use pre-joined view
SELECT * FROM nav_with_dates WHERE update_date = '2024-10-23';

-- Avoid: Manual joins unless needed
SELECT * FROM nav_updates n
JOIN blocks b ON n.update_block_height = b.height
WHERE DATE(b.time) = '2024-10-23';
```

**Filter early:**
```sql
-- Good: Filter before aggregation
SELECT marker_denom, SUM(total_value_usd)
FROM nav_with_dates
WHERE update_date >= '2024-10-01'
GROUP BY marker_denom;

-- Avoid: Filter after aggregation
SELECT * FROM (
    SELECT marker_denom, SUM(total_value_usd) as total
    FROM nav_with_dates
    GROUP BY marker_denom
)
WHERE total > 1000000;
```

---

## Troubleshooting

### Database doesn't exist
```bash
# Build it first
python build_provenance_database.py
```

### No NAV data showing
```bash
# Check if blocks were downloaded
python query_provenance_db.py
# Choose option 9 (Summary statistics)
# If "Total Blocks: 0", run build script again and choose "y" to download blocks
```

### API rate limiting
The scripts include delays (0.05-0.1s between requests). If you get errors:
- Wait a few minutes
- Re-run the script (it will resume where it left off)

### Slow queries
- Make sure indexes exist (run build script with option 1 or 2)
- Use the `nav_with_dates` view instead of manual joins
- Add `LIMIT` to large result sets

---

## Database Maintenance

### Vacuum (optimize size)
```bash
sqlite3 provenance_loans.db "VACUUM;"
```

### Backup
```bash
cp provenance_loans.db provenance_loans_backup.db
```

### Reset and rebuild
```bash
rm provenance_loans.db
python build_provenance_database.py
```

---

## Data Dictionary

### Marker Types
- `MARKER_TYPE_COIN`: Standard cryptocurrency
- `MARKER_TYPE_RESTRICTED`: Restricted (regulated) asset

### Marker Status
- `MARKER_STATUS_ACTIVE`: Active and usable
- `MARKER_STATUS_FINALIZED`: Finalized
- `MARKER_STATUS_PROPOSED`: Proposed but not active

### NAV Fields
- `price_amount`: Price in smallest unit (divide by 1,000,000 for USD)
- `volume`: Number of units
- `total_value_usd`: Calculated as (price_amount / 1,000,000) × volume

### Block Fields
- `height`: Block number (sequential)
- `time`: UTC timestamp
- `num_txs`: Number of transactions in block

---

## Example Use Cases

### 1. Daily Report
```sql
-- Total originations and value today
SELECT
    COUNT(DISTINCT marker_denom) as markers_updated,
    COUNT(*) as nav_updates,
    SUM(total_value_usd) as total_value
FROM nav_with_dates
WHERE update_date = DATE('now');
```

### 2. Portfolio Tracking
```sql
-- Track specific markers over time
SELECT
    update_date,
    marker_denom,
    total_value_usd
FROM nav_with_dates
WHERE marker_denom IN ('marker1', 'marker2', 'marker3')
ORDER BY marker_denom, update_date;
```

### 3. Market Analysis
```sql
-- Compare marker activity by type
SELECT
    marker_type,
    COUNT(DISTINCT marker_denom) as marker_count,
    COUNT(*) as nav_update_count,
    AVG(total_value_usd) as avg_value
FROM nav_with_dates
GROUP BY marker_type;
```

---

## Next Steps

1. ✅ **Build database**: `python build_provenance_database.py`
2. ✅ **Explore data**: `python query_provenance_db.py`
3. ✅ **Export reports**: Use menu option 11
4. ✅ **Integrate**: Connect to your existing tools (Excel, Tableau, etc.)
5. ✅ **Automate**: Set up daily/weekly updates with cron/scheduler

---

## Support

- **Database structure**: See this guide
- **API documentation**: See REST_API_REFERENCE.md
- **General help**: See SOLUTION_SUMMARY.md

---

**You now have a complete SQL database of Provenance blockchain loan data!** 🎉
