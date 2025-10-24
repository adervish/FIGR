#!/bin/bash
# Simple Curl Examples for Provenance Blockchain NAV Queries
# No CLI installation required - just curl and jq!

API="https://api.provenance.io"

echo "=================================="
echo "Provenance NAV Query Examples"
echo "=================================="
echo ""

# Example 1: Get first 10 markers
echo "1. Get first 10 markers"
echo "Command: curl \"${API}/provenance/marker/v1/all?pagination.limit=10\" | jq '.markers[] | {denom: .denom, type: .marker_type}'"
echo ""
curl -s "${API}/provenance/marker/v1/all?pagination.limit=10" | \
  jq '.markers[] | {denom: .denom, type: .marker_type}'
echo ""
echo "Press Enter to continue..."
read

# Example 2: Count total markers (first page)
echo "2. Count markers (first page)"
echo "Command: curl \"${API}/provenance/marker/v1/all?pagination.limit=100\" | jq '.markers | length'"
echo ""
MARKER_COUNT=$(curl -s "${API}/provenance/marker/v1/all?pagination.limit=100" | jq '.markers | length')
echo "Found $MARKER_COUNT markers on first page"
echo ""
echo "Press Enter to continue..."
read

# Example 3: Find markers with NAV
echo "3. Find markers with NAV data"
echo "Command: curl \"${API}/provenance/marker/v1/all?pagination.limit=100\" | jq '.markers[] | select(.net_asset_values | length > 0)'"
echo ""
curl -s "${API}/provenance/marker/v1/all?pagination.limit=100" | \
  jq '.markers[] | select(.net_asset_values | length > 0) | {
    denom: .denom,
    nav_entries: (.net_asset_values | length),
    status: .status
  }'
echo ""
echo "Press Enter to continue..."
read

# Example 4: Search for specific pattern
echo "4. Search for markers containing 'figure'"
echo "Command: curl \"${API}/provenance/marker/v1/all?pagination.limit=100\" | jq '.markers[] | select(.denom | contains(\"figure\"))'"
echo ""
curl -s "${API}/provenance/marker/v1/all?pagination.limit=100" | \
  jq '.markers[] | select(.denom | contains("figure")) | .denom'
echo ""
echo "Press Enter to continue..."
read

# Example 5: Get specific marker (if you have a marker denom)
echo "5. Get specific marker details"
echo ""
echo "Enter a marker denom to query (or press Enter to skip):"
read MARKER_DENOM

if [ ! -z "$MARKER_DENOM" ]; then
  echo ""
  echo "Querying marker: $MARKER_DENOM"
  echo "Command: curl \"${API}/provenance/marker/v1/detail/${MARKER_DENOM}\" | jq '.marker'"
  echo ""
  curl -s "${API}/provenance/marker/v1/detail/${MARKER_DENOM}" | jq '.marker'
  echo ""

  # Show NAV data
  echo "NAV data for $MARKER_DENOM:"
  echo "Command: curl \"${API}/provenance/marker/v1/detail/${MARKER_DENOM}\" | jq '.marker.net_asset_values'"
  echo ""
  curl -s "${API}/provenance/marker/v1/detail/${MARKER_DENOM}" | jq '.marker.net_asset_values'
else
  echo "Skipped."
fi

echo ""
echo "=================================="
echo "Examples completed!"
echo "=================================="
echo ""
echo "Useful commands to try:"
echo ""
echo "# List all active markers"
echo "curl \"${API}/provenance/marker/v1/all?pagination.limit=100\" | jq '.markers[] | select(.status == \"MARKER_STATUS_ACTIVE\") | .denom'"
echo ""
echo "# Find restricted markers (often used for loans)"
echo "curl \"${API}/provenance/marker/v1/all?pagination.limit=100\" | jq '.markers[] | select(.marker_type == \"MARKER_TYPE_RESTRICTED\") | .denom'"
echo ""
echo "# Get marker with NAV values only"
echo "curl \"${API}/provenance/marker/v1/all?pagination.limit=100\" | jq '.markers[] | select(.net_asset_values | length > 0) | {denom: .denom, navs: .net_asset_values}'"
echo ""
