#!/usr/bin/env python3
"""
ETL Pipeline Runner
Main script to execute the complete ETL process for Campaign Exposure Analytics

Usage:
    python etl/run.py
"""
import os
import sys
import json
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


def main():
    """Main ETL pipeline execution"""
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

        # Final Summary
        print("\n" + "=" * 60)
        print(" " * 20 + "✅ SUCCESS!")
        print("=" * 60)
        print("\nTask 1 completed successfully!")
        print("\nDeliverables:")
        print("  ✓ Cleaned datasets saved to: data/cleaned/")
        print("  ✓ Data quality report saved to: etl/reports/")
        print("  ✓ Cleaning report saved to: etl/reports/")
        print("\nNext Steps:")
        print("  • Review the quality reports")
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
