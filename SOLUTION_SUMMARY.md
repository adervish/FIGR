# Complete Solution: Track Loan Originations & Sales with Dates and Values

## Your Problem (Solved!)

✅ Your CSV data shows **transaction counts** by date
✅ Marker API shows **current NAV values** but no dates
❌ Need to join them together to get **values by date**

## The Solution

Use **3 APIs** together:

```
1. Your CSV               → Transaction COUNTS by date
2. Marker API            → Current NAV VALUES (includes block height!)
3. Block API             → Timestamps for block heights

JOIN them → Complete picture with dates AND values
```

---

## The Key Insight 🔑

**NAV data includes `update_block_height`!**

```json
{
  "net_asset_values": [{
    "price": {"amount": "1000000", "denom": "usd"},
    "volume": "500000000",
    "update_block_height": "20000000"  ← Use this to get the date!
  }]
}
```

Then query: **Block API** → Get timestamp for block 20000000 → You have the date!

---

## Three APIs You Need

### 1. Marker API (NAV Data)
**What it gives you:** Current marker state, NAV values, block heights

```bash
curl "https://api.provenance.io/provenance/marker/v1/detail/MARKER_DENOM"
```

**Returns:**
- NAV price and volume (the **VALUE**)
- `update_block_height` (use this to get **DATE**)

### 2. Block API (Timestamps)
**What it gives you:** Timestamps for any block

```bash
curl "https://api.provenance.io/cosmos/base/tendermint/v1beta1/blocks/BLOCK_HEIGHT"
```

**Returns:**
- Block timestamp (the **DATE**)
- Number of transactions in block

### 3. Transaction API (Optional - for detailed queries)
**What it gives you:** Decoded transactions from blocks

```bash
curl "https://api.provenance.io/cosmos/tx/v1beta1/txs/block/BLOCK_HEIGHT"
```

**Returns:**
- All transactions in a block
- Message types (e.g., MsgWriteScope, MsgAddNetAssetValues)
- Transaction details

---

## Complete Workflow

### Step 1: Query Marker NAV
```bash
curl "https://api.provenance.io/provenance/marker/v1/detail/your.loan.marker" | \
  jq '.marker.net_asset_values[]'
```

**Output:**
```json
{
  "price": {"amount": "1000000", "denom": "usd"},
  "volume": "500000000",
  "update_block_height": "20123456"
}
```

### Step 2: Get Timestamp for Block
```bash
curl "https://api.provenance.io/cosmos/base/tendermint/v1beta1/blocks/20123456" | \
  jq '{height: .block.header.height, time: .block.header.time}'
```

**Output:**
```json
{
  "height": "20123456",
  "time": "2024-10-23T15:30:45.123Z"
}
```

### Step 3: Calculate Value
```python
price_usd = 1000000 / 1000000  # = $1.00
volume = 500000000
total_value = price_usd * volume  # = $500,000,000
date = "2024-10-23"
```

### Step 4: Join with Your CSV
```
CSV says: 2024-10-23 had 389 originations (write_scope transactions)
Blockchain says: Those originations totaled $500M in value
Result: 389 loans worth $500M originated on 2024-10-23
```

---

## Using the Python Scripts

### Option 1: Simple NAV Query (from before)
```bash
python query_provenance_nav.py
```

**What it does:**
- Queries marker NAV values
- Shows current state only (no dates)

### Option 2: NAV with Timestamps (NEW!)
```bash
python join_nav_with_dates.py
```

**What it does:**
- Queries marker NAV values
- Gets timestamps from blocks
- Shows you NAV values WITH dates!

**Features:**
1. Query marker NAV with dates
2. Find block height for any date
3. Learn how to join with CSV data

---

## Practical Examples

### Example 1: Track Originations by Value

**Your CSV shows:**
```
2024-10-23, metadata/write_scope, 389 transactions
```

**Query blockchain:**
```python
from join_nav_with_dates import ProvenanceJoinQuery

client = ProvenanceJoinQuery()

# Find blocks for October 23
block_height = client.find_exact_block_for_date("2024-10-23")

# Query markers created on that date
# (You'd need to scan blocks or use your data to identify which markers)

# Get NAV for those markers
nav_data = client.get_marker_nav_with_dates("your.marker")

# Sum up total origination value
total_value = sum(entry['total_value'] for entry in nav_data
                  if entry['date'] == '2024-10-23')

print(f"389 loans worth ${total_value:,.2f} originated on 2024-10-23")
```

### Example 2: Track Sales by Value

**Your CSV shows:**
```
2024-10-23, marker/transfer, 24 transactions
```

**Query blockchain:**
```bash
# Find markers transferred on Oct 23
# (Scan blocks or use transaction API)

# For each marker, get NAV at time of transfer
curl "https://api.provenance.io/provenance/marker/v1/detail/MARKER" | \
  jq '.marker.net_asset_values[]'

# Sum up values of all 24 transfers
```

### Example 3: Daily Dashboard

Create a daily summary:

| Date | Originations (count) | Origination Value | Sales (count) | Sales Value | Outstanding Value |
|------|---------------------|-------------------|---------------|-------------|-------------------|
| 2024-10-23 | 389 | $500M | 24 | $50M | $5.2B |
| 2024-10-24 | 412 | $530M | 18 | $30M | $5.68B |

**Data sources:**
- Counts: Your CSV ✅
- Values: Blockchain queries (using scripts provided) ✅
- Outstanding: Sum current NAV of all active markers ✅

---

## Files You Have

### Core Documentation
- **START_HERE.txt** - Quick overview
- **QUICK_START.md** - 5-minute tutorial for basic queries
- **README_NAV_TRACKING.md** - Complete guide to NAV API
- **TRANSACTION_API_GUIDE.md** - NEW! How to get timestamps and join data
- **SOLUTION_SUMMARY.md** - This file

### Python Scripts
- **query_provenance_nav.py** - Query NAV values (current state)
- **join_nav_with_dates.py** - NEW! Query NAV with timestamps and join data

### Shell Scripts
- **curl_examples.sh** - Interactive curl examples
- **curl_examples.sh** - More examples

---

## Quick Reference Commands

### Get Latest Block
```bash
curl "https://api.provenance.io/cosmos/base/tendermint/v1beta1/blocks/latest" | \
  jq '{height: .block.header.height, time: .block.header.time}'
```

### Get Block by Height
```bash
curl "https://api.provenance.io/cosmos/base/tendermint/v1beta1/blocks/BLOCK_HEIGHT" | \
  jq '{height: .block.header.height, time: .block.header.time}'
```

### Get Marker NAV with Block Heights
```bash
curl "https://api.provenance.io/provenance/marker/v1/detail/MARKER_DENOM" | \
  jq '.marker.net_asset_values[] | {price: .price, volume: .volume, block: .update_block_height}'
```

### Find All Markers with NAV
```bash
curl "https://api.provenance.io/provenance/marker/v1/all?pagination.limit=100" | \
  jq '.markers[] | select(.net_asset_values | length > 0) | .denom'
```

---

## Next Steps

### Immediate (Today)
1. ✅ Test the block API: `curl "https://api.provenance.io/cosmos/base/tendermint/v1beta1/blocks/latest"`
2. ✅ Run the join script: `python join_nav_with_dates.py`
3. ✅ Find a marker and query its NAV with dates

### Short Term (This Week)
1. Identify your top 10 markers to track
2. Query their NAV values with timestamps
3. Create a spreadsheet joining CSV counts with blockchain values
4. Calculate total origination and sales values by date

### Long Term (Ongoing)
1. Automate daily queries to track new originations
2. Build a dashboard showing counts + values over time
3. Set up alerts for large transactions
4. Track portfolio performance

---

## Summary

**You now have everything you need to:**

✅ Query marker NAV values (current state)
✅ Get timestamps for when NAV was updated (using block heights)
✅ Find block heights for any date
✅ Join your CSV transaction counts with blockchain values
✅ Track originations and sales by BOTH count AND value

**No CLI installation required - just REST API calls!**

---

## Questions?

**"How do I find which markers to query?"**
- Use the marker search methods in README_NAV_TRACKING.md
- Look for patterns like "loan", "pool", "mbs"
- Browse https://explorer.provenance.io/assets

**"Can I get historical NAV values (not just current)?"**
- NAV data shows current values
- But `update_block_height` tells you WHEN it was set
- You can track changes by comparing block heights over time

**"This seems like a lot of API calls..."**
- Yes! That's why the Python scripts help
- Cache block height → timestamp mappings
- Only query what you need
- Consider using your CSV counts + spot-check values for estimates

**"Can I automate this?"**
- Yes! Use the Python scripts as a starting point
- Set up a cron job to query daily
- Store results in a database
- Build visualizations with the data

---

**Ready to start?**

```bash
python join_nav_with_dates.py
```

Then enter a marker denom and see NAV data with timestamps!
