#!/usr/bin/env python3
"""
Join Provenance NAV Data with Timestamps

This script demonstrates how to:
1. Query marker NAV data (which includes block height)
2. Get timestamps for those blocks
3. Join with your CSV transaction count data

Requirements:
    pip install requests pandas

Usage:
    python join_nav_with_dates.py
"""

import requests
import json
from datetime import datetime
from typing import Dict, List, Optional
import time


class ProvenanceJoinQuery:
    """Query Provenance blockchain and join NAV data with timestamps"""

    API = "https://api.provenance.io"

    def __init__(self):
        self.session = requests.Session()
        self.block_cache = {}  # Cache block timestamps

    def get_block_info(self, block_height: int) -> Dict:
        """
        Get block information including timestamp

        Args:
            block_height: Block height to query

        Returns:
            Dict with block info
        """
        # Check cache first
        if block_height in self.block_cache:
            return self.block_cache[block_height]

        url = f"{self.API}/cosmos/base/tendermint/v1beta1/blocks/{block_height}"

        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()

            block_info = {
                'height': data['block']['header']['height'],
                'time': data['block']['header']['time'],
                'date': data['block']['header']['time'].split('T')[0],
                'num_txs': len(data['block']['data'].get('txs', []))
            }

            # Cache it
            self.block_cache[block_height] = block_info
            return block_info

        except requests.exceptions.RequestException as e:
            print(f"Error querying block {block_height}: {e}")
            return {}

    def get_marker_nav_with_dates(self, marker_denom: str) -> List[Dict]:
        """
        Get marker NAV data enriched with timestamps from blocks

        Args:
            marker_denom: The marker denomination

        Returns:
            List of NAV entries with timestamps
        """
        # Get marker details
        url = f"{self.API}/provenance/marker/v1/detail/{marker_denom}"

        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error querying marker {marker_denom}: {e}")
            return []

        marker = data.get('marker', {})
        nav_list = marker.get('net_asset_values', [])

        if not nav_list:
            print(f"No NAV data found for {marker_denom}")
            return []

        # Enrich with timestamps
        enriched_nav = []

        for nav in nav_list:
            block_height = int(nav['update_block_height'])

            print(f"  Fetching timestamp for block {block_height}...")

            # Get block info
            block_info = self.get_block_info(block_height)

            if not block_info:
                continue

            # Calculate total value
            price_amount = float(nav['price']['amount']) / 1000000  # Convert to USD
            volume = int(nav['volume'])
            total_value = price_amount * volume

            enriched_nav.append({
                'marker_denom': marker_denom,
                'block_height': block_height,
                'timestamp': block_info['time'],
                'date': block_info['date'],
                'price_amount': price_amount,
                'price_denom': nav['price']['denom'],
                'volume': volume,
                'total_value': total_value
            })

            # Be nice to the API
            time.sleep(0.1)

        return enriched_nav

    def get_latest_block(self) -> Dict:
        """Get latest block info"""
        url = f"{self.API}/cosmos/base/tendermint/v1beta1/blocks/latest"

        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()

            return {
                'height': data['block']['header']['height'],
                'time': data['block']['header']['time'],
                'date': data['block']['header']['time'].split('T')[0]
            }
        except requests.exceptions.RequestException as e:
            print(f"Error querying latest block: {e}")
            return {}

    def estimate_block_for_date(self, target_date: str, reference_block: int = None,
                                reference_time: str = None) -> int:
        """
        Estimate block height for a specific date

        Args:
            target_date: Target date in format "2024-10-23"
            reference_block: Reference block height (if None, gets latest)
            reference_time: Reference timestamp (if None, gets from reference_block)

        Returns:
            Estimated block height
        """
        # Get reference point if not provided
        if reference_block is None or reference_time is None:
            latest = self.get_latest_block()
            reference_block = int(latest['height'])
            reference_time = latest['time']

        # Parse timestamps
        ref_dt = datetime.fromisoformat(reference_time.replace('Z', '+00:00'))
        target_dt = datetime.fromisoformat(f"{target_date}T00:00:00+00:00")

        # Calculate time difference
        time_diff_seconds = (target_dt - ref_dt).total_seconds()

        # Average block time on Provenance is ~5.5 seconds
        AVG_BLOCK_TIME = 5.5
        block_diff = int(time_diff_seconds / AVG_BLOCK_TIME)

        estimated_block = reference_block + block_diff

        return estimated_block

    def find_exact_block_for_date(self, target_date: str) -> int:
        """
        Find the first block on a specific date

        Args:
            target_date: Target date in format "2024-10-23"

        Returns:
            Block height of first block on that date
        """
        print(f"\nFinding first block for {target_date}...")

        # Get estimate
        estimated = self.estimate_block_for_date(target_date)
        print(f"Estimated block: {estimated}")

        # Binary search around estimate
        search_range = 50000  # ~77 hours of blocks
        low = estimated - search_range
        high = estimated + search_range

        found_block = None

        print(f"Searching blocks {low} to {high}...")

        while low <= high:
            mid = (low + high) // 2
            block_info = self.get_block_info(mid)

            if not block_info:
                break

            block_date = block_info['date']

            print(f"  Block {mid}: {block_date}", end='')

            if block_date == target_date:
                found_block = mid
                print(" ✓")
                # Try to find earlier block on same date
                high = mid - 1
            elif block_date < target_date:
                print(" (before target)")
                low = mid + 1
            else:
                print(" (after target)")
                high = mid - 1

            time.sleep(0.05)

        return found_block


def demo_basic_query():
    """Demonstrate basic NAV query with timestamps"""

    print("\n" + "=" * 80)
    print("DEMO 1: Query Marker NAV with Timestamps")
    print("=" * 80)

    client = ProvenanceJoinQuery()

    marker_denom = input("\nEnter a marker denom to query (or press Enter to skip): ").strip()

    if not marker_denom:
        print("Skipped.")
        return

    print(f"\nQuerying marker: {marker_denom}")
    print("-" * 80)

    nav_data = client.get_marker_nav_with_dates(marker_denom)

    if not nav_data:
        print("No NAV data found or error occurred.")
        return

    print(f"\nFound {len(nav_data)} NAV entries:\n")

    for idx, entry in enumerate(nav_data, 1):
        print(f"{idx}. {entry['date']} (Block {entry['block_height']})")
        print(f"   Price: ${entry['price_amount']:,.2f} {entry['price_denom']}")
        print(f"   Volume: {entry['volume']:,}")
        print(f"   Total Value: ${entry['total_value']:,.2f}")
        print()


def demo_find_block_for_date():
    """Demonstrate finding block height for a specific date"""

    print("\n" + "=" * 80)
    print("DEMO 2: Find Block Height for Date")
    print("=" * 80)

    client = ProvenanceJoinQuery()

    # Get date from user
    target_date = input("\nEnter date to search (YYYY-MM-DD, e.g., 2024-10-23): ").strip()

    if not target_date:
        print("Skipped.")
        return

    # Find block
    block_height = client.find_exact_block_for_date(target_date)

    if block_height:
        print(f"\n✅ First block on {target_date}: Block #{block_height}")

        # Get block info
        block_info = client.get_block_info(block_height)
        print(f"   Timestamp: {block_info['time']}")
        print(f"   Transactions: {block_info['num_txs']}")
    else:
        print(f"\n❌ Could not find block for {target_date}")


def demo_join_with_csv():
    """Demonstrate how to join with CSV data"""

    print("\n" + "=" * 80)
    print("DEMO 3: Join NAV Data with CSV Transaction Counts")
    print("=" * 80)

    print("\nThis demo shows how you would join your CSV data with blockchain data.")
    print("\nYour CSV structure:")
    print("  Date, Tx Type, Tx Type Count")
    print("  2024-10-23, metadata/add_net_asset_values, 7538")
    print()

    print("To join:")
    print("1. For each date in your CSV, find the block range using demo_find_block_for_date()")
    print("2. Query markers and get their NAV values at those blocks")
    print("3. Join on date: CSV gives counts, blockchain gives values")
    print()

    print("Example result:")
    print("  Date       | Tx Type                  | Count (CSV) | Total Value (Blockchain)")
    print("  -----------|--------------------------|-------------|-------------------------")
    print("  2024-10-23 | add_net_asset_values     | 7,538       | $150,000,000")
    print("  2024-10-23 | write_scope              | 389         | $50,000,000")
    print()

    print("See join_nav_with_dates.py code for implementation details.")


def main():
    """Main menu"""

    print("\n" + "=" * 80)
    print("Provenance NAV + Timestamp Join Tool")
    print("=" * 80)
    print("\nThis tool demonstrates how to join NAV data with timestamps")
    print("to track loan originations and sales by date AND value.")

    while True:
        print("\n" + "-" * 80)
        print("Choose a demo:")
        print("  1. Query marker NAV with timestamps")
        print("  2. Find block height for a specific date")
        print("  3. Learn how to join with your CSV data")
        print("  4. Exit")
        print("-" * 80)

        choice = input("\nEnter choice (1-4): ").strip()

        if choice == '1':
            demo_basic_query()
        elif choice == '2':
            demo_find_block_for_date()
        elif choice == '3':
            demo_join_with_csv()
        elif choice == '4':
            print("\nGoodbye!")
            break
        else:
            print("Invalid choice. Please enter 1-4.")

    print()


if __name__ == "__main__":
    main()
