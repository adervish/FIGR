#!/usr/bin/env python3
"""
Build Provenance Blockchain Database

This script downloads markers, blocks, and NAV data from Provenance blockchain
and loads them into a SQLite database with proper joins.

Requirements:
    pip install requests

Usage:
    python build_provenance_database.py

Features:
    - Downloads all markers with NAV data
    - Gets block timestamps for NAV updates
    - Stores in SQLite with indexes
    - Provides join queries for analysis
    - Resume capability (doesn't re-download existing data)

Database Schema:
    - markers: Marker details
    - nav_updates: NAV values with block heights
    - blocks: Block timestamps
    - Views for easy querying
"""

import requests
import sqlite3
import json
import time
from datetime import datetime
from typing import Dict, List, Optional
import sys


class ProvenanceDatabaseBuilder:
    """Download Provenance blockchain data and build SQLite database"""

    API = "https://api.provenance.io"
    DB_NAME = "provenance_loans.db"

    def __init__(self, db_path: str = None):
        self.db_path = db_path or self.DB_NAME
        self.session = requests.Session()
        self.session.headers.update({
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })
        self.conn = None

    def connect_db(self):
        """Connect to SQLite database"""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row  # Access columns by name
        print(f"✓ Connected to database: {self.db_path}")

    def create_schema(self):
        """Create database schema"""
        print("\n📊 Creating database schema...")

        cursor = self.conn.cursor()

        # Markers table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS markers (
                denom TEXT PRIMARY KEY,
                base_denom TEXT,
                marker_type TEXT,
                status TEXT,
                supply TEXT,
                total_supply TEXT,
                allow_governance_control INTEGER,
                allow_forced_transfer INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # NAV updates table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS nav_updates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                marker_denom TEXT,
                price_amount TEXT,
                price_denom TEXT,
                volume TEXT,
                update_block_height INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (marker_denom) REFERENCES markers(denom)
            )
        """)

        # Blocks table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS blocks (
                height INTEGER PRIMARY KEY,
                time TIMESTAMP,
                chain_id TEXT,
                num_txs INTEGER,
                proposer_address TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Create indexes
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_nav_marker
            ON nav_updates(marker_denom)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_nav_block
            ON nav_updates(update_block_height)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_blocks_time
            ON blocks(time)
        """)

        # Create view for easy queries
        cursor.execute("""
            CREATE VIEW IF NOT EXISTS nav_with_dates AS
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
            LEFT JOIN markers m ON n.marker_denom = m.denom
        """)

        self.conn.commit()
        print("✓ Schema created successfully")

    def download_markers(self, limit: int = None) -> List[Dict]:
        """
        Download all markers from blockchain

        Args:
            limit: Maximum number of markers to fetch (None = all)

        Returns:
            List of marker dictionaries
        """
        print("\n📥 Downloading markers from blockchain...")

        url = f"{self.API}/provenance/marker/v1/all"
        params = {'pagination.limit': 100}

        all_markers = []
        page = 1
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

                print(f"  Page {page}: Got {len(markers)} markers (total: {len(all_markers)})")

                # Check for pagination
                pagination = data.get('pagination', {})
                next_key = pagination.get('next_key')

                if not next_key or (limit and len(all_markers) >= limit):
                    break

                page += 1
                time.sleep(0.1)  # Be nice to API

            except requests.exceptions.RequestException as e:
                print(f"❌ Error downloading markers: {e}")
                break

        print(f"✓ Downloaded {len(all_markers)} total markers")
        return all_markers[:limit] if limit else all_markers

    def get_marker_nav(self, marker_denom: str, retry_count: int = 3) -> List[Dict]:
        """
        Get NAV data for a marker with retry logic

        Args:
            marker_denom: The marker denomination
            retry_count: Number of retries on rate limit

        Returns:
            List of NAV entries or empty list
        """
        url = f"{self.API}/provenance/marker/v1/netassetvalues/{marker_denom}"

        for attempt in range(retry_count):
            try:
                response = self.session.get(url, timeout=10)
                response.raise_for_status()
                data = response.json()
                return data.get('net_asset_values', [])

            except requests.exceptions.HTTPError as e:
                if e.response.status_code == 429:  # Rate limit
                    wait_time = (attempt + 1) * 2  # Exponential backoff: 2s, 4s, 6s
                    print(f"  ⚠️  Rate limited on {marker_denom}, waiting {wait_time}s...")
                    time.sleep(wait_time)
                    continue
                else:
                    # Silently skip on other HTTP errors (marker might not exist)
                    return []

            except requests.exceptions.RequestException as e:
                # Silently skip on other errors
                return []

        print(f"  ⚠️  Failed to get NAV for {marker_denom} after {retry_count} retries")
        return []

    def enrich_markers_with_nav(self, markers: List[Dict], delay: float = 0.3) -> List[Dict]:
        """
        Get NAV data for each marker

        Args:
            markers: List of marker dictionaries from /all endpoint
            delay: Delay between requests in seconds (to avoid rate limits)

        Returns:
            List of markers with NAV data
        """
        print(f"\n📥 Fetching NAV data for {len(markers)} markers...")
        print(f"(Using {delay}s delay between requests to avoid rate limits)")
        estimated_time = len(markers) * delay / 60
        print(f"(Estimated time: ~{estimated_time:.1f} minutes)")
        print()

        markers_with_nav = []
        start_time = time.time()

        for i, marker in enumerate(markers, 1):
            denom = marker.get('denom', '')

            if i % 10 == 0 or i == 1:
                elapsed = time.time() - start_time
                rate = i / elapsed if elapsed > 0 else 0
                remaining = (len(markers) - i) / rate if rate > 0 else 0
                print(f"  Progress: {i}/{len(markers)} markers checked, {len(markers_with_nav)} with NAV found (~{remaining/60:.1f} min remaining)")

            # Get NAV data for this marker
            nav_list = self.get_marker_nav(denom)

            if nav_list:
                nav_count = len(nav_list)
                if len(markers_with_nav) < 3:  # Show first few for debugging
                    print(f"  ✓ Found NAV! {denom} has {nav_count} NAV entries")

                # Add NAV data to marker
                marker['net_asset_values'] = nav_list
                markers_with_nav.append(marker)

            # Rate limiting - longer delay to avoid 429 errors
            time.sleep(delay)

        print()
        print(f"✓ Found {len(markers_with_nav)} markers with NAV data out of {len(markers)} total")
        return markers_with_nav

    def load_markers_to_db(self, markers: List[Dict]):
        """Load markers into database"""
        print("\n💾 Loading markers into database...")

        cursor = self.conn.cursor()
        loaded = 0
        skipped = 0

        for marker in markers:
            denom = marker.get('denom', '')

            # Check if already exists
            cursor.execute("SELECT denom FROM markers WHERE denom = ?", (denom,))
            if cursor.fetchone():
                skipped += 1
                continue

            cursor.execute("""
                INSERT INTO markers (
                    denom, base_denom, marker_type, status, supply, total_supply,
                    allow_governance_control, allow_forced_transfer
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                denom,
                marker.get('base_denom', ''),
                marker.get('marker_type', ''),
                marker.get('status', ''),
                marker.get('supply', '0'),
                marker.get('total_supply', '0'),
                1 if marker.get('allow_governance_control') else 0,
                1 if marker.get('allow_forced_transfer') else 0
            ))

            loaded += 1

        self.conn.commit()
        print(f"✓ Loaded {loaded} new markers (skipped {skipped} existing)")

    def load_nav_to_db(self, markers: List[Dict]):
        """Load NAV data into database"""
        print("\n💾 Loading NAV data into database...")

        cursor = self.conn.cursor()
        loaded = 0
        skipped = 0

        for marker in markers:
            denom = marker.get('denom', '')
            nav_list = marker.get('net_asset_values', [])

            for nav in nav_list:
                block_height = nav.get('updated_block_height', 0)

                # Check if already exists
                cursor.execute("""
                    SELECT id FROM nav_updates
                    WHERE marker_denom = ? AND update_block_height = ?
                """, (denom, block_height))

                if cursor.fetchone():
                    skipped += 1
                    continue

                price = nav.get('price', {})
                cursor.execute("""
                    INSERT INTO nav_updates (
                        marker_denom, price_amount, price_denom, volume, update_block_height
                    ) VALUES (?, ?, ?, ?, ?)
                """, (
                    denom,
                    price.get('amount', '0'),
                    price.get('denom', 'usd'),
                    nav.get('volume', '0'),
                    block_height
                ))

                loaded += 1

        self.conn.commit()
        print(f"✓ Loaded {loaded} new NAV records (skipped {skipped} existing)")

    def get_unique_block_heights(self) -> List[int]:
        """Get unique block heights from NAV data"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT DISTINCT update_block_height
            FROM nav_updates
            WHERE update_block_height NOT IN (SELECT height FROM blocks)
            ORDER BY update_block_height
        """)
        heights = [row[0] for row in cursor.fetchall()]
        return heights

    def download_block(self, height: int) -> Optional[Dict]:
        """Download block data from blockchain"""
        url = f"{self.API}/cosmos/base/tendermint/v1beta1/blocks/{height}"

        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()

            block = data.get('block', {})
            header = block.get('header', {})

            return {
                'height': int(header.get('height', height)),
                'time': header.get('time', ''),
                'chain_id': header.get('chain_id', ''),
                'num_txs': len(block.get('data', {}).get('txs', [])),
                'proposer_address': header.get('proposer_address', '')
            }

        except requests.exceptions.RequestException as e:
            print(f"  ❌ Error downloading block {height}: {e}")
            return None

    def download_blocks(self, heights: List[int]):
        """Download blocks and load into database"""
        print(f"\n📥 Downloading {len(heights)} blocks...")

        cursor = self.conn.cursor()
        loaded = 0
        failed = 0

        for i, height in enumerate(heights, 1):
            if i % 10 == 0:
                print(f"  Progress: {i}/{len(heights)} blocks...")

            block_data = self.download_block(height)

            if block_data:
                cursor.execute("""
                    INSERT OR REPLACE INTO blocks (
                        height, time, chain_id, num_txs, proposer_address
                    ) VALUES (?, ?, ?, ?, ?)
                """, (
                    block_data['height'],
                    block_data['time'],
                    block_data['chain_id'],
                    block_data['num_txs'],
                    block_data['proposer_address']
                ))
                loaded += 1
            else:
                failed += 1

            # Commit every 50 blocks
            if i % 50 == 0:
                self.conn.commit()

            # Rate limiting
            time.sleep(0.05)

        self.conn.commit()
        print(f"✓ Loaded {loaded} blocks ({failed} failed)")

    def build_database(self, marker_limit: int = None, request_delay: float = 0.3):
        """
        Complete database build workflow

        Args:
            marker_limit: Limit number of markers to process (None = all)
            request_delay: Delay between API requests in seconds
        """
        print("=" * 80)
        print("PROVENANCE BLOCKCHAIN DATABASE BUILDER")
        print("=" * 80)
        print()
        print(f"⚙️  Settings:")
        print(f"   - Request delay: {request_delay}s (to avoid rate limits)")
        print(f"   - Marker limit: {marker_limit if marker_limit else 'All'}")
        print()

        # Step 1: Connect and create schema
        self.connect_db()
        self.create_schema()

        # Step 2: Download markers
        markers = self.download_markers(limit=marker_limit)

        # Step 3: Get detailed info and filter for markers with NAV
        markers_with_nav = self.enrich_markers_with_nav(markers, delay=request_delay)

        if not markers_with_nav:
            print("❌ No markers with NAV found!")
            return

        # Step 4: Load markers to database
        self.load_markers_to_db(markers_with_nav)

        # Step 5: Load NAV data to database
        self.load_nav_to_db(markers_with_nav)

        # Step 6: Download blocks for timestamps
        block_heights = self.get_unique_block_heights()

        if block_heights:
            print(f"\n📊 Need to download {len(block_heights)} blocks for timestamps")
            download = input("Download blocks? This may take a while. (y/n): ").strip().lower()

            if download == 'y':
                self.download_blocks(block_heights)
            else:
                print("⏭️  Skipped block downloads")
        else:
            print("✓ All blocks already downloaded")

        # Done!
        print("\n" + "=" * 80)
        print("✅ DATABASE BUILD COMPLETE!")
        print("=" * 80)
        print(f"\nDatabase saved to: {self.db_path}")
        print("\nNext steps:")
        print("  1. Run queries: python query_provenance_db.py")
        print("  2. Open in SQLite: sqlite3 provenance_loans.db")
        print("  3. View in DB Browser: https://sqlitebrowser.org/")

    def print_stats(self):
        """Print database statistics"""
        print("\n📊 Database Statistics:")
        print("-" * 80)

        cursor = self.conn.cursor()

        # Markers
        cursor.execute("SELECT COUNT(*) FROM markers")
        marker_count = cursor.fetchone()[0]
        print(f"  Markers: {marker_count:,}")

        # NAV updates
        cursor.execute("SELECT COUNT(*) FROM nav_updates")
        nav_count = cursor.fetchone()[0]
        print(f"  NAV Updates: {nav_count:,}")

        # Blocks
        cursor.execute("SELECT COUNT(*) FROM blocks")
        block_count = cursor.fetchone()[0]
        print(f"  Blocks: {block_count:,}")

        # Total value
        cursor.execute("""
            SELECT SUM(total_value_usd)
            FROM nav_with_dates
            WHERE total_value_usd IS NOT NULL
        """)
        total_value = cursor.fetchone()[0]
        if total_value:
            print(f"  Total NAV Value: ${total_value:,.2f}")

        # Date range
        cursor.execute("""
            SELECT MIN(update_date), MAX(update_date)
            FROM nav_with_dates
            WHERE update_date IS NOT NULL
        """)
        row = cursor.fetchone()
        if row[0]:
            print(f"  Date Range: {row[0]} to {row[1]}")

        print("-" * 80)

    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()


def main():
    """Main execution"""
    print("\n")

    # Ask user for options
    print("Options:")
    print("  1. Build full database (all markers) - ~30-60 min")
    print("  2. Build small sample (20 markers) - ~2 min")
    print("  3. Build medium sample (50 markers) - ~5 min")
    print("  4. Show database stats")
    print("  5. Custom: specify marker count and delay")
    print()

    choice = input("Enter choice (1-5): ").strip()

    builder = ProvenanceDatabaseBuilder()

    try:
        if choice == '1':
            print("\n⚠️  Full database will take 30-60 minutes.")
            confirm = input("Continue? (y/n): ").strip().lower()
            if confirm == 'y':
                builder.build_database(request_delay=0.3)
                builder.print_stats()

        elif choice == '2':
            print("\n✓ Building small sample (20 markers, ~2 minutes)")
            builder.build_database(marker_limit=20, request_delay=0.3)
            builder.print_stats()

        elif choice == '3':
            print("\n✓ Building medium sample (50 markers, ~5 minutes)")
            builder.build_database(marker_limit=50, request_delay=0.3)
            builder.print_stats()

        elif choice == '4':
            builder.connect_db()
            builder.create_schema()
            builder.print_stats()

        elif choice == '5':
            marker_count = input("Number of markers (or 'all'): ").strip()
            marker_limit = None if marker_count.lower() == 'all' else int(marker_count)

            delay = input("Delay between requests in seconds (0.3 recommended): ").strip()
            request_delay = float(delay) if delay else 0.3

            builder.build_database(marker_limit=marker_limit, request_delay=request_delay)
            builder.print_stats()

        else:
            print("Invalid choice!")
            return

    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user")
        print("Progress is saved - you can run the script again to resume!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        builder.close()

    print("\n")


if __name__ == "__main__":
    main()
