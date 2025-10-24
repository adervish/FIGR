#!/usr/bin/env python3
"""
Provenance Blockchain NAV Query Script

This script queries Net Asset Values (NAV) for markers on Provenance Blockchain
using the REST API. No CLI installation required!

Requirements:
    pip install requests

Usage:
    python query_provenance_nav.py

    Or import in your own scripts:
    from query_provenance_nav import ProvenanceNAVQuery
    client = ProvenanceNAVQuery()
    markers = client.get_all_markers()
"""

import requests
import json
from typing import Dict, List, Optional


class ProvenanceNAVQuery:
    """
    Query NAV data from Provenance Blockchain using REST API

    Simple wrapper around the Provenance REST API for querying
    marker data and Net Asset Values.

    Example:
        client = ProvenanceNAVQuery()
        nav_data = client.get_marker_nav("your.marker.denom")
        print(nav_data)
    """

    # Public Mainnet REST API Endpoints (no authentication needed!)
    REST_API_ENDPOINTS = [
        "https://api.provenance.io",
        "https://api-provenance.takeshi.team",
        "https://provenance-mainnet-lcd.autostake.com:443",
    ]

    def __init__(self, api_endpoint: str = None):
        """
        Initialize with a specific API endpoint or use default

        Args:
            api_endpoint: REST API endpoint to use. Defaults to official endpoint.
        """
        self.api_endpoint = api_endpoint or self.REST_API_ENDPOINTS[0]
        self.session = requests.Session()
        self.session.headers.update({
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })

    def get_marker_details(self, marker_id: str) -> Dict:
        """
        Get detailed information about a marker including NAV

        Args:
            marker_id: The marker denom or address

        Returns:
            Dict containing marker details including net_asset_values
        """
        url = f"{self.api_endpoint}/provenance/marker/v1/detail/{marker_id}"

        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error querying marker {marker_id}: {e}")
            return {}

    def get_marker_nav(self, marker_id: str) -> List[Dict]:
        """
        Get Net Asset Values for a specific marker

        Args:
            marker_id: The marker denom or address

        Returns:
            List of NAV entries with price, volume, and update_block_height
        """
        marker_details = self.get_marker_details(marker_id)

        if not marker_details:
            return []

        # NAV data is in the marker object
        marker = marker_details.get('marker', {})
        nav_list = marker.get('net_asset_values', [])

        return nav_list

    def get_all_markers(self, pagination_limit: int = 100) -> List[Dict]:
        """
        Get list of all markers on the blockchain

        Args:
            pagination_limit: Number of results per page

        Returns:
            List of marker objects
        """
        url = f"{self.api_endpoint}/provenance/marker/v1/all"
        params = {
            'pagination.limit': pagination_limit
        }

        all_markers = []
        next_key = None

        while True:
            if next_key:
                params['pagination.key'] = next_key

            try:
                response = self.session.get(url, params=params, timeout=10)
                response.raise_for_status()
                data = response.json()

                markers = data.get('markers', [])
                all_markers.extend(markers)

                # Check for pagination
                pagination = data.get('pagination', {})
                next_key = pagination.get('next_key')

                if not next_key:
                    break

            except requests.exceptions.RequestException as e:
                print(f"Error querying all markers: {e}")
                break

        return all_markers

    def find_markers_with_nav(self, marker_list: List[Dict] = None) -> List[Dict]:
        """
        Find all markers that have NAV values set

        Args:
            marker_list: Optional pre-fetched list of markers

        Returns:
            List of markers with NAV data
        """
        if marker_list is None:
            marker_list = self.get_all_markers()

        markers_with_nav = []

        for marker in marker_list:
            nav_values = marker.get('net_asset_values', [])
            if nav_values:
                markers_with_nav.append({
                    'denom': marker.get('denom', 'unknown'),
                    'base_denom': marker.get('base_denom', ''),
                    'marker_type': marker.get('marker_type', ''),
                    'status': marker.get('status', ''),
                    'nav_count': len(nav_values),
                    'nav_values': nav_values
                })

        return markers_with_nav

    def calculate_total_value(self, nav_entry: Dict) -> float:
        """
        Calculate total USD value from NAV entry

        Args:
            nav_entry: NAV entry with price and volume

        Returns:
            Total value in USD
        """
        price = nav_entry.get('price', {})
        amount = float(price.get('amount', 0)) / 1e6  # Assuming 6 decimal places
        volume = int(nav_entry.get('volume', 0))

        return amount * volume

    def format_nav_data(self, marker_id: str, nav_list: List[Dict]) -> None:
        """
        Pretty print NAV data for a marker

        Args:
            marker_id: The marker identifier
            nav_list: List of NAV entries
        """
        print(f"\n{'='*80}")
        print(f"NAV Data for Marker: {marker_id}")
        print(f"{'='*80}")

        if not nav_list:
            print("No NAV data found for this marker.")
            return

        total_value = 0

        for idx, nav in enumerate(nav_list, 1):
            price = nav.get('price', {})
            volume = nav.get('volume', 0)
            update_block = nav.get('update_block_height', 'N/A')

            price_amount = price.get('amount', '0')
            price_denom = price.get('denom', 'unknown')

            # Calculate value
            value_usd = self.calculate_total_value(nav)
            total_value += value_usd

            print(f"\nNAV Entry #{idx}:")
            print(f"  Price: {price_amount} {price_denom}")
            print(f"  Volume: {volume}")
            print(f"  Total Value: ${value_usd:,.2f}")
            print(f"  Updated at Block: {update_block}")

        print(f"\n{'-'*80}")
        print(f"TOTAL VALUE: ${total_value:,.2f}")
        print(f"{'='*80}\n")


def main():
    """
    Interactive example usage of the NAV query tool.

    Provides two main functions:
    1. Query a specific marker by denom
    2. Find all markers with NAV data
    """

    # Initialize the query client
    client = ProvenanceNAVQuery()

    print("\n" + "=" * 80)
    print("Provenance Blockchain NAV Query Tool")
    print("Track loan originations and values using REST API")
    print("=" * 80)

    # Example 1: Query specific marker
    print("\n📊 Option 1: Query Specific Marker")
    print("-" * 80)
    print("Enter a marker denom to see its NAV data.")
    print("Examples: myloan.pool, figure.loan.abc, company.mbs")
    print("(Or press Enter to skip to Option 2)")
    print()
    marker_denom = input("Marker denom: ").strip()

    if marker_denom:
        print(f"\n⏳ Querying marker: {marker_denom}...")
        nav_data = client.get_marker_nav(marker_denom)

        if nav_data:
            client.format_nav_data(marker_denom, nav_data)
        else:
            print(f"❌ No NAV data found for {marker_denom}")
            print("   This marker may not exist or has no NAV values set.")
    else:
        print("⏭️  Skipped.")

    # Example 2: Find all markers with NAV
    print("\n📊 Option 2: Find All Markers with NAV Data")
    print("-" * 80)
    print("This will scan the blockchain for all markers that have NAV values.")
    print("⚠️  This may take 1-2 minutes depending on the number of markers.")
    print()
    response = input("Proceed? (y/n): ").strip().lower()

    if response == 'y':
        print("\n⏳ Step 1/2: Fetching all markers from blockchain...")
        all_markers = client.get_all_markers(pagination_limit=100)
        print(f"✅ Found {len(all_markers)} total markers")

        print("\n⏳ Step 2/2: Filtering for markers with NAV data...")
        markers_with_nav = client.find_markers_with_nav(all_markers)

        print(f"\n{'='*80}")
        print(f"✅ Found {len(markers_with_nav)} markers with NAV data:")
        print(f"{'='*80}\n")

        if not markers_with_nav:
            print("No markers with NAV data found on the first page.")
            print("Try querying more markers or check a different endpoint.")
        else:
            total_all = 0
            for idx, marker in enumerate(markers_with_nav, 1):
                print(f"{idx}. Denom: {marker['denom']}")
                print(f"   Type: {marker['marker_type']}")
                print(f"   Status: {marker['status']}")
                print(f"   NAV Entries: {marker['nav_count']}")

                # Calculate total value
                total_value = sum(
                    client.calculate_total_value(nav)
                    for nav in marker['nav_values']
                )
                total_all += total_value
                print(f"   Total Value: ${total_value:,.2f}")
                print()

            print(f"{'='*80}")
            print(f"💰 GRAND TOTAL VALUE: ${total_all:,.2f}")
            print(f"{'='*80}\n")
    else:
        print("⏭️  Skipped.")

    print("\n" + "=" * 80)
    print("✅ Query completed!")
    print("=" * 80)
    print("\n💡 Tip: Import this module in your own scripts:")
    print("   from query_provenance_nav import ProvenanceNAVQuery")
    print("   client = ProvenanceNAVQuery()")
    print("   markers = client.get_all_markers()")
    print("\n📖 See README_NAV_TRACKING.md for more examples")
    print()


if __name__ == "__main__":
    main()
