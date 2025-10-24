#!/usr/bin/env python3
"""
Quick script to find markers with NAV data

This scans markers looking for NAV data more efficiently.
"""

import requests
import time

API = "https://api.provenance.io"

def search_for_nav_markers(max_to_check=500, delay=0.3):
    """Search through markers to find ones with NAV"""

    print("🔍 Searching for markers with NAV data...")
    print(f"Will check up to {max_to_check} markers with {delay}s delay\n")

    # Get list of markers with pagination
    print("📥 Getting marker list...")
    all_markers = []
    pagination_key = None
    pages_fetched = 0

    while len(all_markers) < max_to_check and pages_fetched < 10:  # Max 10 pages
        params = {'pagination.limit': 100}
        if pagination_key:
            params['pagination.key'] = pagination_key

        response = requests.get(f"{API}/provenance/marker/v1/all", params=params)
        data = response.json()
        markers = data.get('markers', [])
        all_markers.extend(markers)

        pagination_key = data.get('pagination', {}).get('next_key')
        pages_fetched += 1

        if not pagination_key or not markers:
            break

        time.sleep(0.2)  # Small delay between pagination requests

    markers = all_markers
    print(f"Got {len(markers)} markers to check\n")

    markers_with_nav = []

    # Check each marker
    for i, marker in enumerate(markers[:max_to_check], 1):
        denom = marker.get('denom', '')

        # Skip if denom doesn't look like a loan marker
        if not any(keyword in denom.lower() for keyword in ['pool', 'loan', 'mbs', 'securitization', 'pm.', 'figure']):
            continue

        if i % 10 == 0:
            print(f"Progress: {i}/{min(len(markers), max_to_check)} checked, {len(markers_with_nav)} with NAV found")

        # Get NAV using dedicated endpoint
        try:
            nav_response = requests.get(f"{API}/provenance/marker/v1/netassetvalues/{denom}", timeout=10)
            if nav_response.status_code == 429:
                print(f"  ⚠️  Rate limited, waiting 5s...")
                time.sleep(5)
                nav_response = requests.get(f"{API}/provenance/marker/v1/netassetvalues/{denom}", timeout=10)

            nav_response.raise_for_status()
            nav_data = nav_response.json()

            nav_list = nav_data.get('net_asset_values', [])
            if nav_list:
                print(f"  ✅ FOUND! {denom} has {len(nav_list)} NAV entries")
                markers_with_nav.append({
                    'denom': denom,
                    'nav_count': len(nav_list),
                    'marker_type': marker.get('marker_type'),
                    'status': marker.get('status')
                })

                # Show first NAV as example
                if len(markers_with_nav) <= 3:
                    nav = nav_list[0]
                    price = float(nav.get('price', {}).get('amount', 0)) / 1000000
                    volume = float(nav.get('volume', 0))
                    print(f"      Example NAV: ${price:.2f} × {volume:,.0f} = ${price * volume:,.2f}")

        except Exception as e:
            if "429" in str(e):
                print(f"  ⚠️  Rate limited on {denom}")
                time.sleep(5)
            continue

        time.sleep(delay)

    print(f"\n{'='*80}")
    print(f"✅ FOUND {len(markers_with_nav)} MARKERS WITH NAV DATA")
    print('='*80)

    if markers_with_nav:
        print("\nMarkers with NAV:")
        for m in markers_with_nav:
            print(f"  • {m['denom']} ({m['nav_count']} NAV entries, {m['marker_type']})")

        print("\n" + "="*80)
        print("💡 TIP: Use these marker denoms in build_provenance_database.py")
        print("="*80)
    else:
        print("\n❌ No markers with NAV found in the sample checked.")
        print("Try increasing max_to_check or checking more markers.")

    return markers_with_nav

if __name__ == "__main__":
    print("\n")
    markers = search_for_nav_markers(max_to_check=200, delay=0.3)
    print("\n")
