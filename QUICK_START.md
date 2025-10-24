# Quick Start - Track Loan Values on Provenance

## What You Need
- `curl` (already installed on Mac/Linux)
- `jq` (install: `brew install jq` on Mac)
- Python 3 (optional, for batch queries)

## 5-Minute Tutorial

### 1. Test the API (10 seconds)
```bash
curl "https://api.provenance.io/provenance/marker/v1/all?pagination.limit=1"
```
✅ If you see JSON data, you're connected!

### 2. Find Markers with NAV (30 seconds)
```bash
curl "https://api.provenance.io/provenance/marker/v1/all?pagination.limit=100" | \
  jq '.markers[] | select(.net_asset_values | length > 0) | .denom'
```
This lists all markers that have NAV (dollar values) set.

### 3. Query a Specific Marker (30 seconds)
Pick a marker from step 2 and query it:
```bash
curl "https://api.provenance.io/provenance/marker/v1/detail/YOUR_MARKER_DENOM" | \
  jq '.marker.net_asset_values'
```

You'll see output like:
```json
[
  {
    "price": {
      "amount": "1000000",
      "denom": "usd"
    },
    "volume": "500000000",
    "update_block_height": "12345678"
  }
]
```

**This means:**
- Price: $1.00 (1,000,000 ÷ 1,000,000 = 1 USD)
- Volume: 500,000,000 units
- **Total Value: $500,000,000**

### 4. Use Python for Easy Batch Queries (2 minutes)
```bash
# Install
pip install requests

# Run
python query_provenance_nav.py
```

**That's it!** The script will:
- Find all markers with NAV
- Calculate total values
- Show you everything in a nice format

## Common Searches

### Find loan markers
```bash
curl "https://api.provenance.io/provenance/marker/v1/all?pagination.limit=1000" | \
  jq '.markers[] | select(.denom | contains("loan")) | .denom'
```

### Find pool markers
```bash
curl "https://api.provenance.io/provenance/marker/v1/all?pagination.limit=1000" | \
  jq '.markers[] | select(.denom | contains("pool")) | .denom'
```

### Count markers with NAV
```bash
curl "https://api.provenance.io/provenance/marker/v1/all?pagination.limit=1000" | \
  jq '[.markers[] | select(.net_asset_values | length > 0)] | length'
```

## One-Liners

Save these for quick reference:

```bash
# List first 10 marker names
curl -s "https://api.provenance.io/provenance/marker/v1/all?pagination.limit=10" | jq -r '.markers[].denom'

# Get NAV for a marker
curl -s "https://api.provenance.io/provenance/marker/v1/detail/DENOM" | jq '.marker.net_asset_values'

# Find all active markers
curl -s "https://api.provenance.io/provenance/marker/v1/all?pagination.limit=100" | jq '.markers[] | select(.status == "MARKER_STATUS_ACTIVE") | .denom'

# Find restricted markers (typically loans)
curl -s "https://api.provenance.io/provenance/marker/v1/all?pagination.limit=100" | jq '.markers[] | select(.marker_type == "MARKER_TYPE_RESTRICTED") | .denom'
```

## Files in This Folder

- **README_NAV_TRACKING.md** - Complete guide with all details
- **query_provenance_nav.py** - Python script for batch queries
- **curl_examples.sh** - Interactive examples (run: `./curl_examples.sh`)
- **QUICK_START.md** - This file

## What's Next?

1. ✅ Test the curl commands above
2. ✅ Find your loan markers
3. ✅ Query their NAV values
4. ✅ Match with your CSV transaction data
5. ✅ Track originations and sales by VALUE (not just count!)

## Help

**Can't find markers?**
- Browse visually: https://explorer.provenance.io/assets
- Look for patterns: `.loan`, `.pool`, company names

**Need more data?**
- Use pagination: add `&pagination.key=NEXT_KEY` to get more results
- Or use the Python script - it handles pagination automatically

**Want to track historical values?**
- Current API returns latest state only
- For history, you'd need to query at specific block heights
- Or track changes yourself by querying periodically

## Ready?

Start here:
```bash
curl "https://api.provenance.io/provenance/marker/v1/all?pagination.limit=5" | jq '.'
```

Then check out **README_NAV_TRACKING.md** for complete documentation!
