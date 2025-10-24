#!/usr/bin/env python3
"""
Query Provenance Loan Database

Run queries on the SQLite database built by build_provenance_database.py

Usage:
    python query_provenance_db.py

Features:
    - Pre-built queries for common analysis
    - Export to CSV
    - Interactive query mode
    - Daily/monthly aggregations
"""

import sqlite3
import csv
from datetime import datetime
from typing import List, Tuple


class ProvenanceDatabaseQuery:
    """Query Provenance loan database"""

    def __init__(self, db_path: str = "provenance_loans.db"):
        self.db_path = db_path
        self.conn = None

    def connect(self):
        """Connect to database"""
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.row_factory = sqlite3.Row
            print(f"✓ Connected to {self.db_path}")
            return True
        except sqlite3.Error as e:
            print(f"❌ Error connecting to database: {e}")
            return False

    def execute_query(self, query: str, params: tuple = ()) -> List[sqlite3.Row]:
        """Execute a query and return results"""
        cursor = self.conn.cursor()
        cursor.execute(query, params)
        return cursor.fetchall()

    def print_results(self, results: List[sqlite3.Row], title: str = None):
        """Pretty print query results"""
        if title:
            print(f"\n{'='*80}")
            print(title)
            print('='*80)

        if not results:
            print("No results found.")
            return

        # Print header
        columns = results[0].keys()
        header = " | ".join(columns)
        print(header)
        print("-" * len(header))

        # Print rows
        for row in results:
            values = [str(row[col]) if row[col] is not None else "NULL" for col in columns]
            print(" | ".join(values))

        print(f"\nTotal rows: {len(results)}")

    def export_to_csv(self, results: List[sqlite3.Row], filename: str):
        """Export results to CSV"""
        if not results:
            print("No results to export.")
            return

        with open(filename, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=results[0].keys())
            writer.writeheader()
            for row in results:
                writer.writerow(dict(row))

        print(f"✓ Exported {len(results)} rows to {filename}")

    # ========================================================================
    # Pre-built Queries
    # ========================================================================

    def query_all_markers(self):
        """List all markers"""
        query = """
            SELECT
                denom,
                marker_type,
                status,
                supply,
                (SELECT COUNT(*) FROM nav_updates WHERE marker_denom = m.denom) as nav_count
            FROM markers m
            ORDER BY denom
        """
        results = self.execute_query(query)
        self.print_results(results, "All Markers")
        return results

    def query_markers_with_nav(self):
        """List markers with NAV data"""
        query = """
            SELECT
                m.denom,
                m.marker_type,
                m.status,
                COUNT(n.id) as nav_update_count,
                MAX(n.update_block_height) as latest_block,
                MAX(b.time) as latest_update
            FROM markers m
            JOIN nav_updates n ON m.denom = n.marker_denom
            LEFT JOIN blocks b ON n.update_block_height = b.height
            GROUP BY m.denom
            ORDER BY nav_update_count DESC
        """
        results = self.execute_query(query)
        self.print_results(results, "Markers with NAV Data")
        return results

    def query_total_value_by_date(self):
        """Total NAV value by date"""
        query = """
            SELECT
                update_date as date,
                COUNT(DISTINCT marker_denom) as unique_markers,
                COUNT(*) as nav_updates,
                SUM(total_value_usd) as total_value_usd,
                AVG(total_value_usd) as avg_value_usd
            FROM nav_with_dates
            WHERE update_date IS NOT NULL
            GROUP BY update_date
            ORDER BY update_date DESC
            LIMIT 30
        """
        results = self.execute_query(query)
        self.print_results(results, "Total NAV Value by Date (Last 30 Days)")
        return results

    def query_marker_history(self, marker_denom: str):
        """NAV history for a specific marker"""
        query = """
            SELECT
                marker_denom,
                update_date,
                update_time,
                price_usd,
                volume_num,
                total_value_usd,
                update_block_height
            FROM nav_with_dates
            WHERE marker_denom = ?
            ORDER BY update_block_height DESC
        """
        results = self.execute_query(query, (marker_denom,))
        self.print_results(results, f"NAV History for {marker_denom}")
        return results

    def query_top_markers_by_value(self, limit: int = 10):
        """Top markers by total value"""
        query = """
            SELECT
                marker_denom,
                MAX(total_value_usd) as max_value_usd,
                MAX(update_date) as latest_update,
                COUNT(*) as nav_count
            FROM nav_with_dates
            WHERE total_value_usd IS NOT NULL
            GROUP BY marker_denom
            ORDER BY max_value_usd DESC
            LIMIT ?
        """
        results = self.execute_query(query, (limit,))
        self.print_results(results, f"Top {limit} Markers by Value")
        return results

    def query_nav_updates_by_month(self):
        """NAV updates aggregated by month"""
        query = """
            SELECT
                strftime('%Y-%m', update_date) as month,
                COUNT(DISTINCT marker_denom) as unique_markers,
                COUNT(*) as nav_updates,
                SUM(total_value_usd) as total_value_usd,
                AVG(total_value_usd) as avg_value_usd
            FROM nav_with_dates
            WHERE update_date IS NOT NULL
            GROUP BY month
            ORDER BY month DESC
        """
        results = self.execute_query(query)
        self.print_results(results, "NAV Updates by Month")
        return results

    def query_blocks_by_date(self, date: str):
        """Blocks on a specific date"""
        query = """
            SELECT
                height,
                time,
                num_txs
            FROM blocks
            WHERE DATE(time) = ?
            ORDER BY height
        """
        results = self.execute_query(query, (date,))
        self.print_results(results, f"Blocks on {date}")
        return results

    def query_nav_on_date(self, date: str):
        """All NAV updates on a specific date"""
        query = """
            SELECT
                marker_denom,
                update_time,
                price_usd,
                volume_num,
                total_value_usd,
                update_block_height
            FROM nav_with_dates
            WHERE update_date = ?
            ORDER BY total_value_usd DESC
        """
        results = self.execute_query(query, (date,))
        self.print_results(results, f"NAV Updates on {date}")
        return results

    def query_summary_stats(self):
        """Overall summary statistics"""
        queries = {
            "Total Markers": "SELECT COUNT(*) as count FROM markers",
            "Markers with NAV": "SELECT COUNT(DISTINCT marker_denom) as count FROM nav_updates",
            "Total NAV Updates": "SELECT COUNT(*) as count FROM nav_updates",
            "Total Blocks": "SELECT COUNT(*) as count FROM blocks",
            "Total Value (USD)": "SELECT SUM(total_value_usd) as total FROM nav_with_dates",
            "Avg Value per Update (USD)": "SELECT AVG(total_value_usd) as avg FROM nav_with_dates WHERE total_value_usd IS NOT NULL",
            "Date Range": "SELECT MIN(update_date) || ' to ' || MAX(update_date) as range FROM nav_with_dates WHERE update_date IS NOT NULL"
        }

        print(f"\n{'='*80}")
        print("SUMMARY STATISTICS")
        print('='*80)

        for label, query in queries.items():
            result = self.execute_query(query)
            if result:
                value = list(result[0].values())[0]
                if label in ["Total Value (USD)", "Avg Value per Update (USD)"] and value:
                    print(f"{label:30} ${float(value):,.2f}")
                elif value is not None:
                    print(f"{label:30} {value}")
                else:
                    print(f"{label:30} N/A")

        print('='*80)

    def custom_query(self):
        """Execute a custom SQL query"""
        print("\n" + "="*80)
        print("CUSTOM QUERY MODE")
        print("="*80)
        print("Available tables: markers, nav_updates, blocks")
        print("Available view: nav_with_dates (pre-joined with dates)")
        print("Type 'exit' to return to menu")
        print()

        while True:
            query = input("SQL> ").strip()

            if query.lower() == 'exit':
                break

            if not query:
                continue

            try:
                results = self.execute_query(query)
                self.print_results(results)
            except sqlite3.Error as e:
                print(f"❌ Error: {e}")

    def interactive_menu(self):
        """Interactive query menu"""
        while True:
            print("\n" + "="*80)
            print("PROVENANCE LOAN DATABASE - QUERY MENU")
            print("="*80)
            print("1.  Show all markers")
            print("2.  Show markers with NAV data")
            print("3.  Show total value by date")
            print("4.  Show NAV history for specific marker")
            print("5.  Show top markers by value")
            print("6.  Show NAV updates by month")
            print("7.  Show blocks on specific date")
            print("8.  Show NAV updates on specific date")
            print("9.  Show summary statistics")
            print("10. Execute custom SQL query")
            print("11. Export query results to CSV")
            print("12. Exit")
            print("="*80)

            choice = input("\nEnter choice (1-12): ").strip()

            if choice == '1':
                self.query_all_markers()

            elif choice == '2':
                self.query_markers_with_nav()

            elif choice == '3':
                self.query_total_value_by_date()

            elif choice == '4':
                marker = input("Enter marker denom: ").strip()
                if marker:
                    self.query_marker_history(marker)

            elif choice == '5':
                limit = input("How many top markers? (default 10): ").strip()
                limit = int(limit) if limit else 10
                self.query_top_markers_by_value(limit)

            elif choice == '6':
                self.query_nav_updates_by_month()

            elif choice == '7':
                date = input("Enter date (YYYY-MM-DD): ").strip()
                if date:
                    self.query_blocks_by_date(date)

            elif choice == '8':
                date = input("Enter date (YYYY-MM-DD): ").strip()
                if date:
                    self.query_nav_on_date(date)

            elif choice == '9':
                self.query_summary_stats()

            elif choice == '10':
                self.custom_query()

            elif choice == '11':
                print("\nAvailable queries to export:")
                print("  a. All markers")
                print("  b. Total value by date")
                print("  c. Top markers by value")
                export_choice = input("Choose (a-c): ").strip().lower()

                if export_choice == 'a':
                    results = self.query_all_markers()
                    filename = input("Filename (default: markers.csv): ").strip() or "markers.csv"
                    self.export_to_csv(results, filename)

                elif export_choice == 'b':
                    results = self.query_total_value_by_date()
                    filename = input("Filename (default: value_by_date.csv): ").strip() or "value_by_date.csv"
                    self.export_to_csv(results, filename)

                elif export_choice == 'c':
                    results = self.query_top_markers_by_value(100)
                    filename = input("Filename (default: top_markers.csv): ").strip() or "top_markers.csv"
                    self.export_to_csv(results, filename)

            elif choice == '12':
                print("\nGoodbye!")
                break

            else:
                print("Invalid choice!")

    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()


def main():
    """Main execution"""
    querier = ProvenanceDatabaseQuery()

    if not querier.connect():
        print("Cannot connect to database. Run build_provenance_database.py first.")
        return

    try:
        querier.interactive_menu()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        querier.close()


if __name__ == "__main__":
    main()
