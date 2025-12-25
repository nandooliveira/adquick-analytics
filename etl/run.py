#!/usr/bin/env python3
"""
ETL Pipeline Runner
Main script to execute the complete ETL process for Campaign Exposure Analytics

Usage:
    python etl/run.py                    # Full pipeline with database loading
    python etl/run.py --skip-db          # Skip database loading step
"""
import os
import sys
import json
import sqlite3
from datetime import datetime

# Add the project root to the Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from etl.modules import DataLoader, DataQualityChecker, DataCleaner


def save_report(report: dict, filename: str):
    """
    Save report to JSON file

    Args:
        report: Report dictionary
        filename: Output filename
    """
    output_dir = 'etl/reports'
    os.makedirs(output_dir, exist_ok=True)

    filepath = os.path.join(output_dir, filename)
    with open(filepath, 'w') as f:
        json.dump(report, f, indent=2, default=str)

    print(f"📄 Report saved to: {filepath}")


def save_cleaned_data(datasets: dict):
    """
    Save cleaned datasets to Parquet files

    Args:
        datasets: Dictionary of cleaned DataFrames
    """
    output_dir = 'data/cleaned'
    os.makedirs(output_dir, exist_ok=True)

    for name, df in datasets.items():
        if df is not None:
            # Save as Parquet (efficient, preserves types)
            filepath_parquet = os.path.join(output_dir, f'{name}_clean.parquet')
            df.to_parquet(filepath_parquet, index=False, engine='pyarrow')
            print(f"💾 Saved {name} to: {filepath_parquet}")

            # Also save as CSV for easy viewing/debugging
            filepath_csv = os.path.join(output_dir, f'{name}_clean.csv')
            df.to_csv(filepath_csv, index=False)
            print(f"   (CSV copy: {filepath_csv})")


def load_into_database(datasets: dict, db_path: str = 'storage/development.sqlite3'):
    """
    Load cleaned datasets directly into SQLite database
    This is MUCH faster than Rails seed scripts!

    Args:
        datasets: Dictionary of cleaned DataFrames
        db_path: Path to SQLite database
    """
    print("\n" + "▶" * 30)
    print("STEP 4: LOADING INTO DATABASE")
    print("▶" * 30)

    if not os.path.exists(db_path):
        print(f"\n⚠️  Database not found: {db_path}")
        print("   Run 'rails db:create db:migrate' first")
        return

    print(f"\n📍 Target database: {db_path}")

    # Connect to database
    conn = sqlite3.connect(db_path)

    try:
        # Clear existing data
        print("\n🗑️  Clearing existing data...")
        conn.execute("DELETE FROM movements")
        conn.execute("DELETE FROM play_logs")
        conn.execute("DELETE FROM campaigns")
        conn.commit()
        print("✓ Database cleared")

        overall_start = datetime.now()

        # 1. Load Campaigns
        if 'campaigns' in datasets and datasets['campaigns'] is not None:
            print("\n📊 Loading Campaigns...")
            df = datasets['campaigns'].copy()

            # Map columns to database schema
            df = df.rename(columns={'campaign_name': 'name'})
            df['created_at'] = datetime.now()
            df['updated_at'] = datetime.now()

            columns = ['campaign_id', 'name', 'start_date', 'end_date',
                      'budget', 'target_demographic', 'created_at', 'updated_at']

            # Use smaller chunksize to avoid "too many SQL variables" error
            # SQLite limit is ~999 variables, with 8 columns that's ~120 rows per chunk
            df[columns].to_sql('campaigns', conn, if_exists='append',
                              index=False, method='multi', chunksize=100)

            print(f"✓ Loaded {len(df):,} campaigns")

        # 2. Load Play Logs
        if 'play_logs' in datasets and datasets['play_logs'] is not None:
            print("\n📊 Loading Play Logs...")
            start_time = datetime.now()

            df = datasets['play_logs'].copy()
            df['created_at'] = datetime.now()
            df['updated_at'] = datetime.now()

            # Optimize SQLite for bulk insert
            conn.execute("PRAGMA synchronous = OFF")
            conn.execute("PRAGMA journal_mode = MEMORY")

            columns = ['play_log_id', 'unit_id', 'campaign_id', 'campaign_name',
                      'play_start_time', 'play_end_time', 'latitude', 'longitude',
                      'radius_meters', 'budget', 'created_at', 'updated_at']

            # 12 columns * 80 rows = 960 variables (under SQLite limit of 999)
            df[columns].to_sql('play_logs', conn, if_exists='append',
                              index=False, method='multi', chunksize=80)

            conn.execute("PRAGMA synchronous = NORMAL")
            conn.commit()

            elapsed = (datetime.now() - start_time).total_seconds()
            rate = len(df) / elapsed if elapsed > 0 else 0
            print(f"✓ Loaded {len(df):,} play logs in {elapsed:.1f}s ({rate:,.0f} records/sec)")

        # 3. Load Movements (LARGE DATASET - optimized)
        if 'movement_data' in datasets and datasets['movement_data'] is not None:
            print("\n📊 Loading Movements...")
            print("   ⚡ Using optimized bulk insert for millions of records...")
            start_time = datetime.now()

            df = datasets['movement_data'].copy()
            df['created_at'] = datetime.now()
            df['updated_at'] = datetime.now()

            total_rows = len(df)

            # Maximum performance settings
            conn.execute("PRAGMA synchronous = OFF")
            conn.execute("PRAGMA journal_mode = MEMORY")
            conn.execute("PRAGMA temp_store = MEMORY")
            conn.execute("PRAGMA cache_size = 1000000")

            # Load in chunks with progress
            # 7 columns * 140 rows = 980 variables (under SQLite limit)
            chunk_size = 50000  # Process 50k rows at a time
            insert_chunk = 140   # Insert 140 rows per SQL statement
            columns = ['user_id', 'timestamp', 'latitude', 'longitude',
                      'device_type', 'created_at', 'updated_at']

            for i in range(0, total_rows, chunk_size):
                chunk = df[columns].iloc[i:i + chunk_size]
                chunk.to_sql('movements', conn, if_exists='append',
                           index=False, method='multi', chunksize=insert_chunk)

                progress = min(i + chunk_size, total_rows)
                percent = (progress / total_rows) * 100
                elapsed = (datetime.now() - start_time).total_seconds()
                rate = progress / elapsed if elapsed > 0 else 0

                print(f"\r  Progress: {progress:,}/{total_rows:,} "
                      f"({percent:.1f}%) - {rate:,.0f} records/sec",
                      end='', flush=True)

            print()  # New line

            # Restore normal settings
            conn.execute("PRAGMA synchronous = NORMAL")
            conn.execute("PRAGMA journal_mode = DELETE")
            conn.commit()

            elapsed = (datetime.now() - start_time).total_seconds()
            minutes = elapsed / 60
            rate = total_rows / elapsed if elapsed > 0 else 0
            print(f"\n✓ Loaded {total_rows:,} movements in {minutes:.1f} minutes ({rate:,.0f} records/sec)")

        overall_elapsed = (datetime.now() - overall_start).total_seconds()

        print("\n" + "=" * 60)
        print("✅ DATABASE LOADING COMPLETE")
        print("=" * 60)
        print(f"Total loading time: {overall_elapsed/60:.1f} minutes\n")

    finally:
        conn.close()


def main():
    """Main ETL pipeline execution"""
    # Check for --skip-db flag
    skip_db = '--skip-db' in sys.argv

    print("\n" + "=" * 60)
    print(" " * 15 + "ETL PIPELINE - TASK 1")
    print(" " * 10 + "Data Loading and Preprocessing")
    print("=" * 60)
    print(f"\nStarted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    try:
        # Step 1: Load Data
        print("\n" + "▶" * 30)
        print("STEP 1: LOADING DATA")
        print("▶" * 30)

        loader = DataLoader(data_dir='data')
        raw_datasets = loader.load_all()

        # Print dataset info
        info = loader.get_dataset_info()
        print("\n📋 Dataset Information:")
        for name, details in info.items():
            print(f"\n  {name}:")
            print(f"    • Rows: {details['rows']}")
            print(f"    • Columns: {details['columns']}")
            print(f"    • Memory: {details['memory_usage']}")
            print(f"    • Fields: {', '.join(details['column_names'])}")

        # Step 2: Data Quality Checks
        print("\n" + "▶" * 30)
        print("STEP 2: DATA QUALITY CHECKS")
        print("▶" * 30)

        quality_checker = DataQualityChecker()
        quality_report = quality_checker.generate_quality_report(raw_datasets)

        # Print quality summary
        quality_checker.print_summary()

        # Save quality report
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        save_report(quality_report, f'data_quality_report_{timestamp}.json')

        # Step 3: Data Cleaning
        print("\n" + "▶" * 30)
        print("STEP 3: DATA CLEANING")
        print("▶" * 30)

        cleaner = DataCleaner()
        cleaned_datasets = cleaner.clean_all(raw_datasets)

        # Get cleaning summary
        cleaning_summary = cleaner.get_cleaning_summary()

        # Print cleaning summary
        print("\n" + "=" * 60)
        print("CLEANING SUMMARY")
        print("=" * 60)
        for dataset_name, stats in cleaning_summary.items():
            print(f"\n📁 {dataset_name.upper()}")
            print(f"  • Initial rows: {stats['initial_rows']}")
            print(f"  • Final rows: {stats['final_rows']}")
            print(f"  • Rows removed: {stats['rows_removed']} ({stats['removal_percentage']}%)")

        # Save cleaned data
        print("\n" + "▶" * 30)
        print("STEP 4: SAVING CLEANED DATA")
        print("▶" * 30 + "\n")

        save_cleaned_data(cleaned_datasets)

        # Save cleaning report
        cleaning_report = {
            'generated_at': datetime.now().isoformat(),
            'summary': cleaning_summary,
            'cleaned_datasets': {
                name: {
                    'rows': len(df),
                    'columns': len(df.columns),
                    'column_names': list(df.columns)
                }
                for name, df in cleaned_datasets.items() if df is not None
            }
        }
        save_report(cleaning_report, f'cleaning_report_{timestamp}.json')

        # Step 4: Load into Database (unless skipped)
        if not skip_db:
            load_into_database(cleaned_datasets)
        else:
            print("\n⏭️  Skipping database loading (--skip-db flag)")

        # Final Summary
        print("\n" + "=" * 60)
        print(" " * 20 + "✅ SUCCESS!")
        print("=" * 60)
        print("\nTask 1 completed successfully!")
        print("\nDeliverables:")
        print("  ✓ Cleaned datasets saved to: data/cleaned/")
        print("  ✓ Data quality report saved to: etl/reports/")
        print("  ✓ Cleaning report saved to: etl/reports/")
        if not skip_db:
            print("  ✓ Database loaded with all cleaned data")
        print("\nNext Steps:")
        print("  • Review the quality reports")
        if not skip_db:
            print("  • Verify database: rails console")
        print("  • Proceed to Task 2: Exposure Calculation")
        print("\n" + "=" * 60)

        print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        return 0

    except FileNotFoundError as e:
        print(f"\n❌ Error: Data file not found - {e}")
        print("Please ensure the following files exist in the 'data/' directory:")
        print("  • movement_data.csv")
        print("  • play_logs.csv")
        print("  • campaigns.csv (optional)")
        return 1

    except Exception as e:
        print(f"\n❌ Error occurred: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
