# Track Provenance Loan Originations & Values - Simple Guide

## Quick Overview

Your CSV data shows **transaction counts** but not **actual dollar values**. To track loan values, you need to query the **Net Asset Values (NAV)** directly from the blockchain using the REST API.

### Key Concepts

- **Markers** = Loan pools (tokenized assets)
- **NAV** = Net Asset Value (the actual dollar value of assets)
- **Scopes** = Individual loans (NFTs on the blockchain)

### What You Can Track

| Metric | Data Source |
|--------|-------------|
| **Origination COUNT** | Your CSV: `metadata/write_scope` transactions |
| **Origination VALUE** | REST API: NAV at time of scope creation |
| **Sales COUNT** | Your CSV: `marker/transfer` transactions |
| **Sales VALUE** | REST API: NAV at time of transfer |
| **Current Total Value** | REST API: Sum of all current NAV values |

---

## REST API Endpoints

**Base URL:** `https://api.provenance.io`

**No authentication needed** - all queries are public!

### Available Endpoints

```
GET /provenance/marker/v1/all
    - List all markers (with pagination)

GET /provenance/marker/v1/detail/{id}
    - Get specific marker details including NAV

GET /provenance/marker/v1/supply/{id}
    - Get marker supply

GET /provenance/marker/v1/holding/{id}
    - Get accounts holding the marker
```

---

## Quick Start Examples

### 1. List All Markers

```bash
curl "https://api.provenance.io/provenance/marker/v1/all?pagination.limit=10"
```

**With pretty formatting:**
```bash
curl "https://api.provenance.io/provenance/marker/v1/all?pagination.limit=10" | jq '.'
```

### 2. Get Specific Marker (Including NAV)

```bash
curl "https://api.provenance.io/provenance/marker/v1/detail/YOUR_MARKER_DENOM" | jq '.'
```

**Just the NAV data:**
```bash
curl "https://api.provenance.io/provenance/marker/v1/detail/YOUR_MARKER_DENOM" | \
  jq '.marker.net_asset_values'
```

### 3. Find All Markers with NAV Data

```bash
curl "https://api.provenance.io/provenance/marker/v1/all?pagination.limit=1000" | \
  jq '.markers[] | select(.net_asset_values | length > 0) | {
    denom: .denom,
    type: .marker_type,
    status: .status,
    nav_count: (.net_asset_values | length)
  }'
```

### 4. Search for Loan Markers

```bash
curl "https://api.provenance.io/provenance/marker/v1/all?pagination.limit=1000" | \
  jq '.markers[] | select(.denom | contains("loan"))'
```

### 5. Calculate Total Value for a Marker

```bash
curl "https://api.provenance.io/provenance/marker/v1/detail/YOUR_MARKER_DENOM" | \
  jq '.marker.net_asset_values[] | {
    price: .price.amount,
    denom: .price.denom,
    volume: .volume,
    block: .update_block_height
  }'
```

---

## Understanding NAV Response

When you query a marker, the NAV data looks like this:

```json
{
  "marker": {
    "denom": "myloan.pool",
    "marker_type": "MARKER_TYPE_RESTRICTED",
    "status": "MARKER_STATUS_ACTIVE",
    "supply": "1000000000",
    "net_asset_values": [
      {
        "price": {
          "amount": "1000000",    // Price in smallest unit (1 USD = 1,000,000)
          "denom": "usd"
        },
        "volume": "500000000",    // Number of units
        "update_block_height": "12345678"
      }
    ]
  }
}
```

**To calculate total value:**
```
Total Value = (price.amount / 1,000,000) × volume
Example: (1,000,000 / 1,000,000) × 500,000,000 = $500,000,000
```

---

## Step-by-Step: Track Your Loans

### Step 1: Find Your Loan Markers

Try different search patterns:

```bash
# Search for "loan"
curl "https://api.provenance.io/provenance/marker/v1/all?pagination.limit=1000" | \
  jq '.markers[] | select(.denom | contains("loan")) | .denom'

# Search for "pool"
curl "https://api.provenance.io/provenance/marker/v1/all?pagination.limit=1000" | \
  jq '.markers[] | select(.denom | contains("pool")) | .denom'

# List all markers with NAV
curl "https://api.provenance.io/provenance/marker/v1/all?pagination.limit=1000" | \
  jq '.markers[] | select(.net_asset_values | length > 0) | .denom'
```

### Step 2: Query NAV for Each Marker

Once you have marker denoms:

```bash
# Get NAV data
curl "https://api.provenance.io/provenance/marker/v1/detail/YOUR_MARKER_DENOM" | \
  jq '.marker.net_asset_values[]'
```

### Step 3: Correlate with Your CSV Data

1. Your CSV shows dates when `metadata/add_net_asset_values` transactions occurred
2. Match these dates with the NAV values from the API
3. Track changes over time by comparing block heights

---

## Using Python (Recommended for Batch Queries)

Python is easier for querying many markers at once.

**Install:**
```bash
pip install requests
```

**Run:**
```bash
python query_provenance_nav.py
```

**Or use it in your own script:**

```python
from query_provenance_nav import ProvenanceNAVQuery

# Initialize
client = ProvenanceNAVQuery()

# Get all markers
markers = client.get_all_markers()

# Find markers with NAV
markers_with_nav = client.find_markers_with_nav(markers)

# Print results
for marker in markers_with_nav:
    print(f"{marker['denom']}: {marker['nav_count']} NAV entries")

    # Calculate total value
    total_value = sum(
        client.calculate_total_value(nav)
        for nav in marker['nav_values']
    )
    print(f"Total Value: ${total_value:,.2f}\n")
```

---

## Pagination

The API limits results per page. To get all markers:

```bash
# First page
curl "https://api.provenance.io/provenance/marker/v1/all?pagination.limit=100"

# Next page (use pagination.key from previous response)
curl "https://api.provenance.io/provenance/marker/v1/all?pagination.limit=100&pagination.key=NEXT_KEY"
```

**Python script handles this automatically!**

---

## Example: Complete Workflow

### Goal: Find total value of all loan markers

```bash
#!/bin/bash

# 1. Get all markers with NAV
echo "Finding markers with NAV data..."
curl -s "https://api.provenance.io/provenance/marker/v1/all?pagination.limit=1000" | \
  jq -r '.markers[] | select(.net_asset_values | length > 0) | .denom' > markers_with_nav.txt

# 2. Query each marker and save
echo "Querying NAV data..."
while read marker; do
  echo "Querying: $marker"
  curl -s "https://api.provenance.io/provenance/marker/v1/detail/$marker" | \
    jq '.marker.net_asset_values[]' > "nav_${marker}.json"
done < markers_with_nav.txt

echo "Done! NAV data saved to nav_*.json files"
```

---

## Common Use Cases

### Use Case 1: Track Daily Originations by Value

1. From your CSV: Count `metadata/write_scope` per day (origination count)
2. From API: Get NAV values at those block heights (origination value)
3. Sum up total origination value per day

### Use Case 2: Track Loan Sales by Value

1. From your CSV: Count `marker/transfer` per day (sales count)
2. From API: Get NAV at transfer time (sales value)
3. Calculate total sales volume per day

### Use Case 3: Monitor Outstanding Loan Value

1. Query all active loan markers
2. Sum their current NAV values
3. Track changes over time

---

## Helpful jq Filters

**Get just marker names:**
```bash
jq '.markers[].denom'
```

**Get markers by status:**
```bash
jq '.markers[] | select(.status == "MARKER_STATUS_ACTIVE")'
```

**Get markers by type:**
```bash
jq '.markers[] | select(.marker_type == "MARKER_TYPE_RESTRICTED")'
```

**Count markers:**
```bash
jq '.markers | length'
```

**Sum NAV volumes:**
```bash
jq '[.marker.net_asset_values[].volume | tonumber] | add'
```

---

## Network Information

### Mainnet (Production)
- **API:** `https://api.provenance.io`
- **Chain ID:** `pio-mainnet-1`
- **Explorer:** https://explorer.provenance.io

### Testnet (Testing)
- **API:** `https://rest.test.provenance.io`
- **Chain ID:** `pio-testnet-1`
- **Explorer:** https://explorer.test.provenance.io

---

## Troubleshooting

### No NAV data returned?
- Check if the marker denom is spelled correctly
- Some markers may not have NAV set
- Try querying a different marker

### Pagination issues?
- Use `pagination.limit=100` to get more results
- Use the Python script for automatic pagination

### Need historical NAV data?
- The API returns current state only
- For historical data, you need to query at specific block heights
- Or use the Explorer API (may have historical caching)

---

## Next Steps

1. ✅ **Test the API** - Run the curl examples above
2. ✅ **Identify your markers** - Search for loan-related markers
3. ✅ **Try the Python script** - Easier for batch queries
4. ✅ **Correlate with CSV data** - Match NAV updates with transaction dates
5. ✅ **Build tracking dashboard** - Automate queries to track values over time

---

## Resources

- **Provenance API Docs:** https://developer.provenance.io/docs/build/libraries/
- **Marker Module:** https://developer.provenance.io/docs/sdk/marker/
- **Explorer:** https://explorer.provenance.io
- **GitHub:** https://github.com/provenance-io/provenance

---

## Questions?

Common patterns to look for in marker names:
- `*.loan`
- `*.pool`
- `*.mbs` (Mortgage-Backed Securities)
- Organization prefixes (e.g., `figure.*`, `company.loan.*`)

Start exploring at: https://explorer.provenance.io/assets
