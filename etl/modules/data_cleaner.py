"""
Data Cleaner Module
Handles data cleaning and preprocessing operations
"""
import pandas as pd
import numpy as np
from typing import Dict, Tuple


class DataCleaner:
    """Cleans and preprocesses datasets"""

    def __init__(self):
        self.cleaning_stats = {}

    def clean_movement_data(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict]:
        """
        Clean movement data

        Args:
            df: Raw movement data DataFrame

        Returns:
            Tuple of (cleaned DataFrame, cleaning statistics)
        """
        print("🧹 Cleaning movement data...")
        initial_rows = len(df)
        stats = {'initial_rows': initial_rows}

        # Create a copy to avoid modifying original
        df_clean = df.copy()

        # Remove rows with missing critical fields (user_id, timestamp)
        critical_missing = df_clean[['user_id', 'timestamp']].isna().any(axis=1).sum()
        df_clean = df_clean.dropna(subset=['user_id', 'timestamp'])
        stats['removed_critical_missing'] = int(critical_missing)

        # Remove rows with invalid coordinates
        invalid_coords = (
            (df_clean['latitude'] < -90) | (df_clean['latitude'] > 90) |
            (df_clean['longitude'] < -180) | (df_clean['longitude'] > 180)
        ).sum()
        df_clean = df_clean[
            (df_clean['latitude'] >= -90) & (df_clean['latitude'] <= 90) &
            (df_clean['longitude'] >= -180) & (df_clean['longitude'] <= 180)
        ]
        stats['removed_invalid_coords'] = int(invalid_coords)

        # Remove rows with missing coordinates
        missing_coords = df_clean[['latitude', 'longitude']].isna().any(axis=1).sum()
        df_clean = df_clean.dropna(subset=['latitude', 'longitude'])
        stats['removed_missing_coords'] = int(missing_coords)

        # Remove future timestamps
        try:
            now = pd.Timestamp.now(tz=df_clean['timestamp'].dt.tz) if hasattr(df_clean['timestamp'].dt, 'tz') and df_clean['timestamp'].dt.tz else pd.Timestamp.now()
            future_timestamps = (df_clean['timestamp'] > now).sum()
            df_clean = df_clean[df_clean['timestamp'] <= now]
            stats['removed_future_timestamps'] = int(future_timestamps)
        except:
            stats['removed_future_timestamps'] = 0

        # Remove duplicates
        duplicates = df_clean.duplicated(subset=['user_id', 'timestamp']).sum()
        df_clean = df_clean.drop_duplicates(subset=['user_id', 'timestamp'])
        stats['removed_duplicates'] = int(duplicates)

        # Fill missing device_type with 'unknown'
        missing_device = df_clean['device_type'].isna().sum()
        df_clean['device_type'] = df_clean['device_type'].fillna('unknown')
        stats['filled_device_type'] = int(missing_device)

        # Sort by timestamp
        df_clean = df_clean.sort_values('timestamp').reset_index(drop=True)

        stats['final_rows'] = len(df_clean)
        stats['rows_removed'] = initial_rows - len(df_clean)
        stats['removal_percentage'] = round(
            (stats['rows_removed'] / initial_rows) * 100, 2
        )

        print(f"  ✓ Removed {stats['rows_removed']} rows ({stats['removal_percentage']}%)")
        print(f"  ✓ Final dataset: {stats['final_rows']} rows")

        self.cleaning_stats['movement_data'] = stats
        return df_clean, stats

    def clean_play_logs(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict]:
        """
        Clean play logs data

        Args:
            df: Raw play logs DataFrame

        Returns:
            Tuple of (cleaned DataFrame, cleaning statistics)
        """
        print("\n🧹 Cleaning play logs...")
        initial_rows = len(df)
        stats = {'initial_rows': initial_rows}

        # Create a copy
        df_clean = df.copy()

        # Remove rows with missing critical fields
        critical_cols = ['play_log_id', 'unit_id', 'campaign_id', 'play_start_time']
        critical_missing = df_clean[critical_cols].isna().any(axis=1).sum()
        df_clean = df_clean.dropna(subset=critical_cols)
        stats['removed_critical_missing'] = int(critical_missing)

        # Remove rows with invalid time windows
        invalid_windows = (
            df_clean['play_end_time'].notna() &
            (df_clean['play_end_time'] < df_clean['play_start_time'])
        ).sum()
        df_clean = df_clean[
            df_clean['play_end_time'].isna() |
            (df_clean['play_end_time'] >= df_clean['play_start_time'])
        ]
        stats['removed_invalid_windows'] = int(invalid_windows)

        # For missing play_end_time, assume 30 seconds duration
        missing_end_time = df_clean['play_end_time'].isna().sum()
        df_clean['play_end_time'] = df_clean['play_end_time'].fillna(
            df_clean['play_start_time'] + pd.Timedelta(seconds=30)
        )
        stats['filled_end_time'] = int(missing_end_time)

        # Remove rows with invalid coordinates
        invalid_coords = (
            (df_clean['latitude'] < -90) | (df_clean['latitude'] > 90) |
            (df_clean['longitude'] < -180) | (df_clean['longitude'] > 180)
        ).sum()
        df_clean = df_clean[
            (df_clean['latitude'] >= -90) & (df_clean['latitude'] <= 90) &
            (df_clean['longitude'] >= -180) & (df_clean['longitude'] <= 180)
        ]
        stats['removed_invalid_coords'] = int(invalid_coords)

        # Remove rows with missing coordinates
        missing_coords = df_clean[['latitude', 'longitude']].isna().any(axis=1).sum()
        df_clean = df_clean.dropna(subset=['latitude', 'longitude'])
        stats['removed_missing_coords'] = int(missing_coords)

        # Remove rows with invalid radius
        invalid_radius = (df_clean['radius_meters'] <= 0).sum()
        df_clean = df_clean[
            df_clean['radius_meters'].isna() | (df_clean['radius_meters'] > 0)
        ]
        stats['removed_invalid_radius'] = int(invalid_radius)

        # Fill missing radius with median (or default 100m)
        missing_radius = df_clean['radius_meters'].isna().sum()
        median_radius = df_clean['radius_meters'].median()
        default_radius = median_radius if not pd.isna(median_radius) else 100
        df_clean['radius_meters'] = df_clean['radius_meters'].fillna(default_radius)
        stats['filled_radius'] = int(missing_radius)

        # Remove rows with negative budget
        negative_budget = (df_clean['budget'] < 0).sum()
        df_clean = df_clean[df_clean['budget'] >= 0]
        stats['removed_negative_budget'] = int(negative_budget)

        # Remove duplicates
        duplicates = df_clean.duplicated(subset=['play_log_id']).sum()
        df_clean = df_clean.drop_duplicates(subset=['play_log_id'])
        stats['removed_duplicates'] = int(duplicates)

        # Sort by play_start_time
        df_clean = df_clean.sort_values('play_start_time').reset_index(drop=True)

        stats['final_rows'] = len(df_clean)
        stats['rows_removed'] = initial_rows - len(df_clean)
        stats['removal_percentage'] = round(
            (stats['rows_removed'] / initial_rows) * 100, 2
        )

        print(f"  ✓ Removed {stats['rows_removed']} rows ({stats['removal_percentage']}%)")
        print(f"  ✓ Final dataset: {stats['final_rows']} rows")

        self.cleaning_stats['play_logs'] = stats
        return df_clean, stats

    def clean_campaigns(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict]:
        """
        Clean campaigns data

        Args:
            df: Raw campaigns DataFrame

        Returns:
            Tuple of (cleaned DataFrame, cleaning statistics)
        """
        if df is None:
            return None, {}

        print("\n🧹 Cleaning campaigns...")
        initial_rows = len(df)
        stats = {'initial_rows': initial_rows}

        # Create a copy
        df_clean = df.copy()

        # Remove rows with missing campaign_id
        missing_id = df_clean['campaign_id'].isna().sum()
        df_clean = df_clean.dropna(subset=['campaign_id'])
        stats['removed_missing_id'] = int(missing_id)

        # Remove rows with invalid date ranges (end before start)
        invalid_dates = (
            df_clean['end_date'].notna() & df_clean['start_date'].notna() &
            (df_clean['end_date'] < df_clean['start_date'])
        ).sum()
        df_clean = df_clean[
            df_clean['end_date'].isna() | df_clean['start_date'].isna() |
            (df_clean['end_date'] >= df_clean['start_date'])
        ]
        stats['removed_invalid_dates'] = int(invalid_dates)

        # Remove rows with negative budget
        negative_budget = (df_clean['budget'] < 0).sum()
        df_clean = df_clean[df_clean['budget'] >= 0]
        stats['removed_negative_budget'] = int(negative_budget)

        # Remove duplicates
        duplicates = df_clean.duplicated(subset=['campaign_id']).sum()
        df_clean = df_clean.drop_duplicates(subset=['campaign_id'])
        stats['removed_duplicates'] = int(duplicates)

        stats['final_rows'] = len(df_clean)
        stats['rows_removed'] = initial_rows - len(df_clean)
        stats['removal_percentage'] = round(
            (stats['rows_removed'] / initial_rows) * 100, 2
        )

        print(f"  ✓ Removed {stats['rows_removed']} rows ({stats['removal_percentage']}%)")
        print(f"  ✓ Final dataset: {stats['final_rows']} rows")

        self.cleaning_stats['campaigns'] = stats
        return df_clean, stats

    def clean_all(self, datasets: Dict[str, pd.DataFrame]) -> Dict[str, pd.DataFrame]:
        """
        Clean all datasets

        Args:
            datasets: Dictionary of raw DataFrames

        Returns:
            Dictionary of cleaned DataFrames
        """
        print("=" * 60)
        print("DATA CLEANING")
        print("=" * 60)

        cleaned_datasets = {}

        if 'movement_data' in datasets:
            cleaned_datasets['movement_data'], _ = self.clean_movement_data(
                datasets['movement_data']
            )

        if 'play_logs' in datasets:
            cleaned_datasets['play_logs'], _ = self.clean_play_logs(
                datasets['play_logs']
            )

        if 'campaigns' in datasets:
            cleaned_datasets['campaigns'], _ = self.clean_campaigns(
                datasets['campaigns']
            )

        print("\n✅ Data cleaning completed!\n")
        return cleaned_datasets

    def get_cleaning_summary(self) -> Dict:
        """
        Get summary of cleaning operations

        Returns:
            Dictionary with cleaning statistics
        """
        return self.cleaning_stats
