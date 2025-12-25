"""
Data Quality Checker Module
Performs comprehensive data quality checks and generates reports
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from datetime import datetime


class DataQualityChecker:
    """Performs data quality checks on datasets"""

    def __init__(self):
        self.quality_report = {}

    def check_missing_values(self, df: pd.DataFrame, dataset_name: str) -> Dict:
        """
        Check for missing values in the dataset

        Args:
            df: DataFrame to check
            dataset_name: Name of the dataset

        Returns:
            Dictionary with missing value statistics
        """
        missing_stats = {}
        total_rows = len(df)

        for column in df.columns:
            missing_count = df[column].isna().sum()
            if missing_count > 0:
                missing_stats[column] = {
                    'count': int(missing_count),
                    'percentage': round((missing_count / total_rows) * 100, 2)
                }

        return {
            'dataset': dataset_name,
            'total_rows': total_rows,
            'columns_with_missing': missing_stats,
            'total_missing_cells': sum(s['count'] for s in missing_stats.values())
        }

    def check_data_types(self, df: pd.DataFrame, dataset_name: str) -> Dict:
        """
        Check data type consistency

        Args:
            df: DataFrame to check
            dataset_name: Name of the dataset

        Returns:
            Dictionary with data type information
        """
        type_info = {}

        for column in df.columns:
            type_info[column] = {
                'dtype': str(df[column].dtype),
                'unique_values': int(df[column].nunique()),
                'has_nulls': bool(df[column].isna().any())
            }

        return {
            'dataset': dataset_name,
            'columns': type_info
        }

    def check_date_ranges(self, df: pd.DataFrame, date_columns: List[str],
                         dataset_name: str) -> Dict:
        """
        Validate date ranges and time windows

        Args:
            df: DataFrame to check
            date_columns: List of datetime column names
            dataset_name: Name of the dataset

        Returns:
            Dictionary with date range information
        """
        date_info = {}

        for col in date_columns:
            if col in df.columns:
                valid_dates = df[col].dropna()
                if len(valid_dates) > 0:
                    date_info[col] = {
                        'min': str(valid_dates.min()),
                        'max': str(valid_dates.max()),
                        'range_days': (valid_dates.max() - valid_dates.min()).days,
                        'invalid_dates': int(df[col].isna().sum())
                    }

        return {
            'dataset': dataset_name,
            'date_columns': date_info
        }

    def check_outliers(self, df: pd.DataFrame, numeric_columns: List[str],
                      dataset_name: str) -> Dict:
        """
        Identify outliers using IQR method

        Args:
            df: DataFrame to check
            numeric_columns: List of numeric column names
            dataset_name: Name of the dataset

        Returns:
            Dictionary with outlier information
        """
        outlier_info = {}

        for col in numeric_columns:
            if col in df.columns:
                valid_data = df[col].dropna()
                if len(valid_data) > 0:
                    Q1 = valid_data.quantile(0.25)
                    Q3 = valid_data.quantile(0.75)
                    IQR = Q3 - Q1
                    lower_bound = Q1 - 1.5 * IQR
                    upper_bound = Q3 + 1.5 * IQR

                    outliers = valid_data[(valid_data < lower_bound) |
                                         (valid_data > upper_bound)]

                    outlier_info[col] = {
                        'count': int(len(outliers)),
                        'percentage': round((len(outliers) / len(valid_data)) * 100, 2),
                        'min_value': float(valid_data.min()),
                        'max_value': float(valid_data.max()),
                        'mean': float(valid_data.mean()),
                        'median': float(valid_data.median()),
                        'std': float(valid_data.std()),
                        'lower_bound': float(lower_bound),
                        'upper_bound': float(upper_bound)
                    }

        return {
            'dataset': dataset_name,
            'numeric_columns': outlier_info
        }

    def check_movement_data_quality(self, df: pd.DataFrame) -> Dict:
        """
        Specific quality checks for movement data

        Args:
            df: Movement data DataFrame

        Returns:
            Dictionary with quality check results
        """
        checks = {
            'dataset': 'movement_data',
            'issues': []
        }

        # Check for invalid coordinates
        invalid_lat = ((df['latitude'] < -90) | (df['latitude'] > 90)).sum()
        invalid_lon = ((df['longitude'] < -180) | (df['longitude'] > 180)).sum()

        if invalid_lat > 0:
            checks['issues'].append(f"Invalid latitude values: {invalid_lat}")
        if invalid_lon > 0:
            checks['issues'].append(f"Invalid longitude values: {invalid_lon}")

        # Check for duplicate records
        duplicates = df.duplicated(subset=['user_id', 'timestamp']).sum()
        if duplicates > 0:
            checks['issues'].append(f"Duplicate user-timestamp pairs: {duplicates}")

        # Check for future timestamps
        try:
            # Handle both timezone-aware and naive timestamps
            now = pd.Timestamp.now(tz=df['timestamp'].dt.tz) if hasattr(df['timestamp'].dt, 'tz') and df['timestamp'].dt.tz else pd.Timestamp.now()
            future_dates = (df['timestamp'] > now).sum()
            if future_dates > 0:
                checks['issues'].append(f"Future timestamps: {future_dates}")
        except:
            # Skip future timestamp check if there's a timezone issue
            pass

        return checks

    def check_play_logs_quality(self, df: pd.DataFrame) -> Dict:
        """
        Specific quality checks for play logs

        Args:
            df: Play logs DataFrame

        Returns:
            Dictionary with quality check results
        """
        checks = {
            'dataset': 'play_logs',
            'issues': []
        }

        # Check for invalid time windows (end before start)
        invalid_windows = (df['play_end_time'] < df['play_start_time']).sum()
        if invalid_windows > 0:
            checks['issues'].append(
                f"Invalid time windows (end before start): {invalid_windows}"
            )

        # Check for invalid radius
        invalid_radius = (df['radius_meters'] <= 0).sum()
        if invalid_radius > 0:
            checks['issues'].append(f"Invalid radius values (<=0): {invalid_radius}")

        # Check for negative budget
        negative_budget = (df['budget'] < 0).sum()
        if negative_budget > 0:
            checks['issues'].append(f"Negative budget values: {negative_budget}")

        # Check for invalid coordinates
        invalid_lat = ((df['latitude'] < -90) | (df['latitude'] > 90)).sum()
        invalid_lon = ((df['longitude'] < -180) | (df['longitude'] > 180)).sum()

        if invalid_lat > 0:
            checks['issues'].append(f"Invalid latitude values: {invalid_lat}")
        if invalid_lon > 0:
            checks['issues'].append(f"Invalid longitude values: {invalid_lon}")

        return checks

    def generate_quality_report(self, datasets: Dict[str, pd.DataFrame]) -> Dict:
        """
        Generate comprehensive quality report for all datasets

        Args:
            datasets: Dictionary of DataFrames

        Returns:
            Complete quality report
        """
        print("=" * 60)
        print("DATA QUALITY CHECKS")
        print("=" * 60)

        report = {
            'generated_at': datetime.now().isoformat(),
            'datasets': {}
        }

        # Check movement data
        if 'movement_data' in datasets and datasets['movement_data'] is not None:
            df = datasets['movement_data']
            print("\n📊 Checking Movement Data...")

            report['datasets']['movement_data'] = {
                'missing_values': self.check_missing_values(df, 'movement_data'),
                'data_types': self.check_data_types(df, 'movement_data'),
                'date_ranges': self.check_date_ranges(
                    df, ['timestamp'], 'movement_data'
                ),
                'outliers': self.check_outliers(
                    df, ['latitude', 'longitude'], 'movement_data'
                ),
                'specific_checks': self.check_movement_data_quality(df)
            }

        # Check play logs
        if 'play_logs' in datasets and datasets['play_logs'] is not None:
            df = datasets['play_logs']
            print("\n📊 Checking Play Logs...")

            report['datasets']['play_logs'] = {
                'missing_values': self.check_missing_values(df, 'play_logs'),
                'data_types': self.check_data_types(df, 'play_logs'),
                'date_ranges': self.check_date_ranges(
                    df, ['play_start_time', 'play_end_time'], 'play_logs'
                ),
                'outliers': self.check_outliers(
                    df, ['latitude', 'longitude', 'radius_meters', 'budget'],
                    'play_logs'
                ),
                'specific_checks': self.check_play_logs_quality(df)
            }

        # Check campaigns (if exists)
        if 'campaigns' in datasets and datasets['campaigns'] is not None:
            df = datasets['campaigns']
            print("\n📊 Checking Campaigns...")

            report['datasets']['campaigns'] = {
                'missing_values': self.check_missing_values(df, 'campaigns'),
                'data_types': self.check_data_types(df, 'campaigns'),
                'date_ranges': self.check_date_ranges(
                    df, ['start_date', 'end_date'], 'campaigns'
                ),
                'outliers': self.check_outliers(df, ['budget'], 'campaigns')
            }

        print("\n✅ Quality checks completed!\n")
        self.quality_report = report
        return report

    def print_summary(self):
        """Print a human-readable summary of the quality report"""
        if not self.quality_report:
            print("No quality report available. Run generate_quality_report() first.")
            return

        print("=" * 60)
        print("DATA QUALITY SUMMARY")
        print("=" * 60)

        for dataset_name, checks in self.quality_report['datasets'].items():
            print(f"\n📁 {dataset_name.upper()}")
            print("-" * 60)

            # Missing values
            missing = checks['missing_values']
            print(f"\n  Missing Values:")
            if missing['columns_with_missing']:
                for col, stats in missing['columns_with_missing'].items():
                    print(f"    • {col}: {stats['count']} ({stats['percentage']}%)")
            else:
                print("    ✓ No missing values")

            # Specific issues
            if 'specific_checks' in checks and checks['specific_checks']['issues']:
                print(f"\n  ⚠️  Issues Found:")
                for issue in checks['specific_checks']['issues']:
                    print(f"    • {issue}")
            else:
                print(f"\n  ✓ No specific issues found")

        print("\n" + "=" * 60)
