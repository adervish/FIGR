# Provenance Blockchain - Transaction API with Timestamps

## Problem Statement

The **Marker API** (`/provenance/marker/v1/`) shows **current state only** - no date/timestamp information.

To track originations and sales **over time**, you need to query **transactions** with timestamps and join them with NAV data.

---

## Solution: Use Transaction & Block APIs

Provenance uses Cosmos SDK, which provides transaction queries with timestamps.

### Key APIs

1. **Block API** - Get block info with timestamps
2. **Transaction API** - Get transactions from blocks
3. **Marker API** - Get current NAV state (already covered)

---

## API Endpoints

### 1. Get Latest Block (with timestamp)

```bash
GET /cosmos/base/tendermint/v1beta1/blocks/latest
```

**Example:**
```bash
curl "https://api.provenance.io/cosmos/base/tendermint/v1beta1/blocks/latest" | jq '.'
```

**Response:**
```json
{
  "block": {
    "header": {
      "height": "27027113",
      "time": "2025-10-23T14:48:22.190779542Z",
      ...
    },
    "data": {
      "txs": ["base64_encoded_tx..."]
    }
  }
}
```

### 2. Get Specific Block

```bash
GET /cosmos/base/tendermint/v1beta1/blocks/{height}
```

**Example:**
```bash
curl "https://api.provenance.io/cosmos/base/tendermint/v1beta1/blocks/27027100" | \
  jq '{height: .block.header.height, time: .block.header.time, num_txs: (.block.data.txs | length)}'
```

### 3. Get Decoded Transactions from Block

```bash
GET /cosmos/tx/v1beta1/txs/block/{height}
```

**Example:**
```bash
curl "https://api.provenance.io/cosmos/tx/v1beta1/txs/block/27027100" | jq '.'
```

**Response shows:**
- Decoded transaction messages
- Message types (e.g., `/provenance.metadata.v1.MsgWriteScope`)
- Transaction details

---

## Your CSV Data Shows Block Height!

Looking back at your NAV query guide, the NAV response includes `update_block_height`:

```json
{
  "net_asset_values": [
    {
      "price": {"amount": "1000000", "denom": "usd"},
      "volume": "500000000",
      "update_block_height": "12345678"  ← THIS IS THE KEY!
    }
  ]
}
```

**You can use this to get the timestamp!**

---

## Complete Workflow: Tracking Originations with Dates

### Step 1: Get Marker NAV Data

```bash
curl "https://api.provenance.io/provenance/marker/v1/detail/YOUR_MARKER_DENOM" | \
  jq '.marker.net_asset_values[] | {price: .price, volume: .volume, block: .update_block_height}'
```

**Output:**
```json
{
  "price": {"amount": "1000000", "denom": "usd"},
  "volume": "500000000",
  "block": "20000000"
}
```

### Step 2: Get Timestamp for That Block

```bash
BLOCK_HEIGHT=20000000
curl "https://api.provenance.io/cosmos/base/tendermint/v1beta1/blocks/${BLOCK_HEIGHT}" | \
  jq '{block: .block.header.height, timestamp: .block.header.time}'
```

**Output:**
```json
{
  "block": "20000000",
  "timestamp": "2024-10-23T10:30:45.123456789Z"
}
```

### Step 3: Join the Data

Now you have:
- **NAV value** from Step 1
- **Timestamp** from Step 2
- **Transaction count** from your CSV

---

## Tracking Transaction Types Over Time

### Method 1: Query Transactions by Block Range

Loop through blocks to find specific transaction types:

```bash
#!/bin/bash

START_BLOCK=27027000
END_BLOCK=27027100

for ((block=$START_BLOCK; block<=$END_BLOCK; block++)); do
  echo "Checking block $block..."

  # Get block timestamp
  TIMESTAMP=$(curl -s "https://api.provenance.io/cosmos/base/tendermint/v1beta1/blocks/$block" | \
    jq -r '.block.header.time')

  # Get transactions and their types
  TXS=$(curl -s "https://api.provenance.io/cosmos/tx/v1beta1/txs/block/$block" | \
    jq -r '.txs[] | .body.messages[] | ."@type"')

  # Print results
  if [ ! -z "$TXS" ]; then
    echo "Block $block at $TIMESTAMP:"
    echo "$TXS"
    echo ""
  fi
done
```

### Method 2: Use Your CSV + Block API

Your CSV already has transaction **counts per day**. Now add **values**:

```bash
#!/bin/bash

# Example: Get NAV value at specific date
# From your CSV: 2024-10-23 had X metadata/add_net_asset_values transactions

# 1. Find block height range for that date
# (You'll need to binary search or use block height from your data)

# 2. Query blocks in that range to find NAV transactions
for block in $(seq 27000000 27010000); do
  TIMESTAMP=$(curl -s "https://api.provenance.io/cosmos/base/tendermint/v1beta1/blocks/$block" | \
    jq -r '.block.header.time')

  DATE=$(echo $TIMESTAMP | cut -d'T' -f1)

  if [ "$DATE" == "2024-10-23" ]; then
    echo "Block $block on $DATE"
    # Check for NAV transactions in this block
  fi
done
```

---

## Python Script: Join NAV with Timestamps

```python
import requests
from datetime import datetime

API = "https://api.provenance.io"

def get_block_timestamp(block_height):
    """Get timestamp for a specific block"""
    url = f"{API}/cosmos/base/tendermint/v1beta1/blocks/{block_height}"
    response = requests.get(url)
    data = response.json()
    return data['block']['header']['time']

def get_marker_nav_with_timestamps(marker_denom):
    """Get NAV data with timestamps"""

    # Get NAV data
    url = f"{API}/provenance/marker/v1/detail/{marker_denom}"
    response = requests.get(url)
    marker_data = response.json()

    nav_list = marker_data.get('marker', {}).get('net_asset_values', [])

    # Add timestamps
    results = []
    for nav in nav_list:
        block_height = nav['update_block_height']
        timestamp = get_block_timestamp(block_height)

        results.append({
            'block_height': block_height,
            'timestamp': timestamp,
            'date': timestamp.split('T')[0],
            'price': nav['price']['amount'],
            'denom': nav['price']['denom'],
            'volume': nav['volume'],
            'total_value': (float(nav['price']['amount']) / 1000000) * int(nav['volume'])
        })

    return results

# Example usage
marker = "your.marker.denom"
nav_history = get_marker_nav_with_timestamps(marker)

for entry in nav_history:
    print(f"{entry['date']}: ${entry['total_value']:,.2f} (Block {entry['block_height']})")
```

---

## Joining CSV Data with Blockchain Data

### Your CSV Data Structure
```csv
Date,Tx Type,Tx Type Count
2024-10-23,metadata/add_net_asset_values,7538
2024-10-23,metadata/write_scope,389
2024-10-23,marker/transfer,24
```

### Enriched Data with Values

| Date | Tx Type | Count (from CSV) | Total Value (from Blockchain) |
|------|---------|------------------|-------------------------------|
| 2024-10-23 | metadata/add_net_asset_values | 7,538 | Query NAV at blocks on this date |
| 2024-10-23 | metadata/write_scope | 389 | Query scopes created on this date |
| 2024-10-23 | marker/transfer | 24 | Query transfer amounts on this date |

### Strategy

1. **Date → Block Height Range**
   - Use block API to find height range for each date
   - Cache this mapping (it doesn't change)

2. **Block Height → Transactions**
   - Query transactions in blocks from that date
   - Filter by transaction type

3. **Transaction → NAV Value**
   - Extract marker denom from transaction
   - Query current or historical NAV
   - Calculate total value

---

## Block Height ↔ Date Mapping

### Find Block Height for a Specific Date

```bash
#!/bin/bash

TARGET_DATE="2024-10-23"

# Binary search or iterate through blocks
# Example: check blocks around your date

for block in $(seq 20000000 20001000 10000); do
  TIMESTAMP=$(curl -s "https://api.provenance.io/cosmos/base/tendermint/v1beta1/blocks/$block" | \
    jq -r '.block.header.time')
  DATE=$(echo $TIMESTAMP | cut -d'T' -f1)

  echo "Block $block: $DATE"

  if [ "$DATE" == "$TARGET_DATE" ]; then
    echo "Found it! Block $block is on $TARGET_DATE"
    break
  fi
done
```

### Calculate Approximate Block Height

Provenance blocks are approximately **every 5-6 seconds**.

```python
from datetime import datetime, timedelta

# Known reference point (from latest block query)
REFERENCE_BLOCK = 27027113
REFERENCE_TIME = datetime.fromisoformat("2025-10-23T14:48:22Z")

# Average block time (seconds)
AVG_BLOCK_TIME = 5.5

def estimate_block_height(target_date):
    """Estimate block height for a given date"""
    target_datetime = datetime.fromisoformat(target_date)
    time_diff = (target_datetime - REFERENCE_TIME).total_seconds()
    block_diff = int(time_diff / AVG_BLOCK_TIME)

    estimated_block = REFERENCE_BLOCK + block_diff
    return estimated_block

# Example
target = "2024-10-23T00:00:00"
estimated_block = estimate_block_height(target)
print(f"Estimated block height for {target}: {estimated_block}")
```

---

## Complete Example: Track Loan Originations by Date & Value

```python
import requests
from datetime import datetime

API = "https://api.provenance.io"

def get_transactions_by_date(date_str, tx_type_filter=None):
    """
    Get all transactions of a specific type on a given date

    Args:
        date_str: Date in format "2024-10-23"
        tx_type_filter: Message type to filter (e.g., "MsgWriteScope")

    Returns:
        List of transactions with timestamps
    """

    # Step 1: Find block range for this date
    # (Simplified - you'd use binary search or cached mapping)
    estimated_block = estimate_block_for_date(date_str)
    start_block = estimated_block - 5000  # ~7 hours before
    end_block = estimated_block + 5000    # ~7 hours after

    transactions = []

    # Step 2: Query blocks in this range
    for block in range(start_block, end_block, 100):  # Check every 100th block
        # Get block info
        block_data = requests.get(
            f"{API}/cosmos/base/tendermint/v1beta1/blocks/{block}"
        ).json()

        block_time = block_data['block']['header']['time']
        block_date = block_time.split('T')[0]

        # Skip if not our target date
        if block_date != date_str:
            continue

        # Get transactions from this block
        txs_data = requests.get(
            f"{API}/cosmos/tx/v1beta1/txs/block/{block}"
        ).json()

        # Filter by transaction type
        for tx in txs_data.get('txs', []):
            for msg in tx['body']['messages']:
                if tx_type_filter and tx_type_filter in msg['@type']:
                    transactions.append({
                        'block': block,
                        'timestamp': block_time,
                        'type': msg['@type'],
                        'message': msg
                    })

    return transactions

# Example: Find all scope creations on 2024-10-23
scopes = get_transactions_by_date("2024-10-23", "MsgWriteScope")
print(f"Found {len(scopes)} scope creations")

# Get NAV values for these scopes
for scope_tx in scopes[:5]:  # First 5 for demo
    scope_id = scope_tx['message'].get('scope', {}).get('scope_id', 'unknown')
    print(f"Scope {scope_id} created at {scope_tx['timestamp']}")
```

---

## Practical Recommendations

### Option 1: Use Your CSV + Spot Check Values (Easiest)

1. Your CSV gives you **transaction counts** per day ✅
2. Spot check a few markers to get **sample values**
3. Extrapolate total values based on samples

**Pros:** Fast, uses data you already have
**Cons:** Estimates, not exact values

### Option 2: Block-by-Block Historical Scan (Most Accurate)

1. Query blocks for date range from your CSV
2. Extract all relevant transactions
3. Calculate exact values for each transaction

**Pros:** Exact, complete historical data
**Cons:** Slow, many API calls

### Option 3: Hybrid Approach (Recommended)

1. Use CSV for overview (counts per day)
2. Query blockchain for high-value transactions
3. Focus on specific markers/dates of interest

**Pros:** Balanced accuracy and speed
**Cons:** Requires some manual analysis

---

## Summary

**Key Insight:** NAV data includes `update_block_height` - use this to get timestamps!

**APIs You Need:**
1. `/provenance/marker/v1/detail/{id}` - Get NAV with block heights
2. `/cosmos/base/tendermint/v1beta1/blocks/{height}` - Get timestamps
3. `/cosmos/tx/v1beta1/txs/block/{height}` - Get transactions (optional)

**Workflow:**
```
CSV (counts) + Marker API (NAV + block) + Block API (timestamp) = Complete Picture
```

You can now track originations and sales by both **COUNT** (from CSV) and **VALUE** (from blockchain)!
