"""
Data Loader Module
Responsible for loading CSV datasets and performing initial validations
"""
import pandas as pd
import os
from typing import Dict, Tuple


class DataLoader:
    """Handles loading of CSV datasets"""

    def __init__(self, data_dir: str = 'data'):
        """
        Initialize the DataLoader

        Args:
            data_dir: Directory containing the CSV files
        """
        self.data_dir = data_dir
        self.datasets = {}

    def load_movement_data(self) -> pd.DataFrame:
        """
        Load movement data CSV

        Returns:
            DataFrame with movement data
        """
        filepath = os.path.join(self.data_dir, 'movement_data.csv')
        print(f"Loading movement data from {filepath}...")

        df = pd.read_csv(filepath)

        # Convert timestamp to datetime
        df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')

        # Ensure numeric types
        df['latitude'] = pd.to_numeric(df['latitude'], errors='coerce')
        df['longitude'] = pd.to_numeric(df['longitude'], errors='coerce')

        print(f"✓ Loaded {len(df)} movement records")
        self.datasets['movement_data'] = df
        return df

    def load_play_logs(self) -> pd.DataFrame:
        """
        Load play logs CSV

        Returns:
            DataFrame with play logs
        """
        filepath = os.path.join(self.data_dir, 'play_logs.csv')
        print(f"Loading play logs from {filepath}...")

        df = pd.read_csv(filepath)

        # Convert timestamps to datetime
        df['play_start_time'] = pd.to_datetime(df['play_start_time'], errors='coerce')
        df['play_end_time'] = pd.to_datetime(df['play_end_time'], errors='coerce')

        # Ensure numeric types
        df['latitude'] = pd.to_numeric(df['latitude'], errors='coerce')
        df['longitude'] = pd.to_numeric(df['longitude'], errors='coerce')
        df['radius_meters'] = pd.to_numeric(df['radius_meters'], errors='coerce')
        df['budget'] = pd.to_numeric(df['budget'], errors='coerce')

        print(f"✓ Loaded {len(df)} play log records")
        self.datasets['play_logs'] = df
        return df

    def load_campaigns(self) -> pd.DataFrame:
        """
        Load campaigns CSV (optional)

        Returns:
            DataFrame with campaign details or None if file doesn't exist
        """
        filepath = os.path.join(self.data_dir, 'campaigns.csv')

        if not os.path.exists(filepath):
            print("⚠ campaigns.csv not found (optional)")
            return None

        print(f"Loading campaigns from {filepath}...")

        df = pd.read_csv(filepath)

        # Convert dates to datetime
        df['start_date'] = pd.to_datetime(df['start_date'], errors='coerce')
        df['end_date'] = pd.to_datetime(df['end_date'], errors='coerce')

        # Ensure numeric types
        df['budget'] = pd.to_numeric(df['budget'], errors='coerce')

        print(f"✓ Loaded {len(df)} campaign records")
        self.datasets['campaigns'] = df
        return df

    def load_all(self) -> Dict[str, pd.DataFrame]:
        """
        Load all datasets

        Returns:
            Dictionary with all loaded datasets
        """
        print("=" * 60)
        print("LOADING DATASETS")
        print("=" * 60)

        self.load_movement_data()
        self.load_play_logs()
        self.load_campaigns()

        print("\n✅ All datasets loaded successfully!\n")
        return self.datasets

    def get_dataset_info(self) -> Dict[str, Dict]:
        """
        Get basic information about loaded datasets

        Returns:
            Dictionary with dataset information
        """
        info = {}

        for name, df in self.datasets.items():
            if df is not None:
                info[name] = {
                    'rows': len(df),
                    'columns': len(df.columns),
                    'memory_usage': f"{df.memory_usage(deep=True).sum() / 1024**2:.2f} MB",
                    'column_names': list(df.columns)
                }

        return info
