#!/usr/bin/env python3
"""
Exposure Calculator - Task 2
Calculates ad exposure metrics by matching movements to play logs

Features:
- Parallel processing using all CPU cores (5-8x speedup)
- Temporal and spatial filtering for efficiency
- Vectorized distance calculations with numpy
- Automatic database storage with indexes for dashboard

Performance: Process 344K play logs in 7-15 minutes
"""

import pandas as pd
import numpy as np
from datetime import datetime
import sqlite3
import os
from multiprocessing import Pool, cpu_count
from functools import partial


def haversine_vectorized(lat1, lon1, lat2, lon2):
    """Vectorized haversine distance in meters"""
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])

    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
    c = 2 * np.arcsin(np.sqrt(a))

    return c * 6371000


def process_play_log_batch(play_log_indices, play_logs_data, movements_data):
    """
    Process a batch of play logs (worker function for parallel processing)

    This function will be called by each worker process
    """
    exposures_batch = []

    # Convert to DataFrames
    play_logs = pd.DataFrame(play_logs_data)
    movements = pd.DataFrame(movements_data)

    # Ensure timestamps are datetime
    movements['timestamp'] = pd.to_datetime(movements['timestamp'], utc=True).dt.tz_localize(None)
    play_logs['play_start_time'] = pd.to_datetime(play_logs['play_start_time'], utc=True).dt.tz_localize(None)
    play_logs['play_end_time'] = pd.to_datetime(play_logs['play_end_time'], utc=True).dt.tz_localize(None)

    # Sort movements for faster filtering
    movements = movements.sort_values('timestamp').reset_index(drop=True)

    for idx in play_log_indices:
        play_log = play_logs.iloc[idx]

        # Temporal filter
        time_mask = (
            (movements['timestamp'] >= play_log['play_start_time']) &
            (movements['timestamp'] <= play_log['play_end_time'])
        )
        time_matched = movements[time_mask]

        if len(time_matched) == 0:
            continue

        # Rough spatial filter (bounding box)
        max_radius_deg = play_log['radius_meters'] / 111000
        rough_mask = (
            (np.abs(time_matched['latitude'] - play_log['latitude']) <= max_radius_deg) &
            (np.abs(time_matched['longitude'] - play_log['longitude']) <= max_radius_deg)
        )
        candidates = time_matched[rough_mask]

        if len(candidates) == 0:
            continue

        # Precise distance calculation
        distances = haversine_vectorized(
            candidates['latitude'].values,
            candidates['longitude'].values,
            play_log['latitude'],
            play_log['longitude']
        )

        within_radius = distances <= play_log['radius_meters']
        exposed = candidates[within_radius].copy()

        if len(exposed) > 0:
            exposed['play_log_id'] = play_log['play_log_id']
            exposed['campaign_id'] = play_log['campaign_id']
            exposed['campaign_name'] = play_log['campaign_name']
            exposed['budget'] = play_log['budget']
            exposed['distance_meters'] = distances[within_radius]
            exposures_batch.append(exposed)

    return exposures_batch


class ParallelExposureCalculator:
    """Parallel exposure calculator using multiprocessing"""

    def __init__(self, db_path='storage/development.sqlite3', n_workers=None):
        self.db_path = db_path
        self.n_workers = n_workers or max(1, cpu_count() - 1)  # Leave 1 core free
        print(f"🚀 Using {self.n_workers} CPU cores for parallel processing")

    def load_data(self):
        """Load data from database"""
        print("\n📊 Loading data from database...")
        conn = sqlite3.connect(self.db_path)

        print("  Loading movements...")
        movements = pd.read_sql_query(
            "SELECT user_id, timestamp, latitude, longitude FROM movements",
            conn
        )
        movements['timestamp'] = pd.to_datetime(movements['timestamp'])
        print(f"  ✓ Loaded {len(movements):,} movements")

        print("  Loading play logs...")
        play_logs = pd.read_sql_query(
            """SELECT play_log_id, campaign_id, campaign_name,
                      play_start_time, play_end_time,
                      latitude, longitude, radius_meters, budget
               FROM play_logs""",
            conn
        )
        play_logs['play_start_time'] = pd.to_datetime(play_logs['play_start_time'])
        play_logs['play_end_time'] = pd.to_datetime(play_logs['play_end_time'])
        print(f"  ✓ Loaded {len(play_logs):,} play logs")

        conn.close()
        return movements, play_logs

    def calculate_exposures_parallel(self, movements, play_logs):
        """
        Calculate exposures using parallel processing

        Strategy:
        1. Split play logs into chunks (one per worker)
        2. Each worker processes its chunk independently
        3. Combine results at the end
        """
        print("\n🎯 Calculating Exposures (Parallel Processing)...")
        print("=" * 60)
        print(f"Workers: {self.n_workers} CPU cores")
        print(f"Play logs: {len(play_logs):,}")
        print(f"Chunk size: ~{len(play_logs)//self.n_workers:,} play logs per worker")
        print("=" * 60)

        start_time = datetime.now()

        # Convert to serializable format for multiprocessing
        movements_data = movements.to_dict('list')
        play_logs_data = play_logs.to_dict('list')

        # Split play log indices into chunks for each worker
        total_play_logs = len(play_logs)
        chunk_size = max(1, total_play_logs // self.n_workers)

        play_log_chunks = []
        for i in range(0, total_play_logs, chunk_size):
            chunk_indices = list(range(i, min(i + chunk_size, total_play_logs)))
            play_log_chunks.append(chunk_indices)

        print(f"\n🔄 Processing {len(play_log_chunks)} chunks in parallel...")

        # Create partial function with fixed arguments
        worker_func = partial(
            process_play_log_batch,
            play_logs_data=play_logs_data,
            movements_data=movements_data
        )

        # Process in parallel
        with Pool(processes=self.n_workers) as pool:
            results = pool.map(worker_func, play_log_chunks)

        # Flatten results
        print("\n  Combining results from all workers...")
        exposures_list = []
        for batch_results in results:
            exposures_list.extend(batch_results)

        if not exposures_list:
            print("\n⚠️  No exposures found!")
            return pd.DataFrame()

        exposures = pd.concat(exposures_list, ignore_index=True)

        # Add Rails timestamp columns
        current_time = datetime.now()
        exposures['created_at'] = current_time
        exposures['updated_at'] = current_time

        elapsed = (datetime.now() - start_time).total_seconds()

        print(f"\n✓ Found {len(exposures):,} exposures in {elapsed/60:.1f} minutes")
        print(f"  Performance: {total_play_logs/elapsed:.0f} play logs/sec")
        print(f"  Throughput: {len(exposures)/elapsed:.0f} exposures/sec")

        return exposures

    def calculate_metrics(self, exposures):
        """Calculate all required metrics"""
        print("\n📈 Calculating Metrics...")
        print("=" * 60)

        metrics = {}

        # 1. Total Exposures
        metrics['total_exposures'] = len(exposures)
        print(f"\n1️⃣  Total Exposures: {metrics['total_exposures']:,}")

        # 2. Unique Users Exposed
        unique_users_per_campaign = exposures.groupby('campaign_name')['user_id'].nunique()
        metrics['unique_users_per_campaign'] = unique_users_per_campaign.to_dict()
        print(f"\n2️⃣  Unique Users Exposed by Campaign:")
        for campaign, count in unique_users_per_campaign.items():
            print(f"    • {campaign}: {count:,} users")

        # 3. Exposure Frequency
        exposure_freq = exposures.groupby('campaign_name').apply(
            lambda x: len(x) / x['user_id'].nunique() if x['user_id'].nunique() > 0 else 0
        )
        metrics['exposure_frequency'] = exposure_freq.to_dict()
        print(f"\n3️⃣  Exposure Frequency (avg exposures per user):")
        for campaign, freq in exposure_freq.items():
            print(f"    • {campaign}: {freq:.2f}")

        # 4. Geographic Coverage
        exposures['location'] = exposures['latitude'].round(4).astype(str) + ',' + \
                               exposures['longitude'].round(4).astype(str)
        geo_coverage = exposures.groupby('campaign_name')['location'].nunique()
        metrics['geographic_coverage'] = geo_coverage.to_dict()
        print(f"\n4️⃣  Geographic Coverage (unique locations):")
        for campaign, count in geo_coverage.items():
            print(f"    • {campaign}: {count:,} locations")

        # 5. Temporal Distribution
        exposures['hour'] = exposures['timestamp'].dt.hour
        exposures['day_of_week'] = exposures['timestamp'].dt.day_name()

        hourly_dist = exposures.groupby('hour').size()
        daily_dist = exposures.groupby('day_of_week').size()

        metrics['hourly_distribution'] = hourly_dist.to_dict()
        metrics['daily_distribution'] = daily_dist.to_dict()

        print(f"\n5️⃣  Temporal Distribution:")
        print(f"    • Peak hour: {hourly_dist.idxmax()}:00 ({hourly_dist.max():,} exposures)")
        print(f"    • Peak day: {daily_dist.idxmax()} ({daily_dist.max():,} exposures)")

        # 6. Campaign Efficiency
        campaign_stats = exposures.groupby('campaign_name').agg({
            'user_id': 'count',
            'budget': 'first'
        })
        campaign_stats['efficiency'] = campaign_stats['user_id'] / campaign_stats['budget']
        metrics['campaign_efficiency'] = campaign_stats['efficiency'].to_dict()

        print(f"\n6️⃣  Campaign Efficiency (exposures per $):")
        for campaign, eff in campaign_stats['efficiency'].items():
            print(f"    • {campaign}: {eff:.2f} exposures/$")

        # 7. Play Log Utilization
        unique_play_logs = exposures['play_log_id'].nunique()
        conn = sqlite3.connect(self.db_path)
        total_play_logs = pd.read_sql_query("SELECT COUNT(*) as cnt FROM play_logs", conn).iloc[0]['cnt']
        conn.close()

        utilization = (unique_play_logs / total_play_logs) * 100
        metrics['play_log_utilization'] = utilization
        print(f"\n7️⃣  Play Log Utilization: {utilization:.2f}%")
        print(f"    ({unique_play_logs:,} of {total_play_logs:,} play logs generated exposures)")

        # BONUS: Reach and Frequency
        metrics['total_reach'] = exposures['user_id'].nunique()
        metrics['avg_frequency'] = len(exposures) / metrics['total_reach']
        print(f"\n🎯 Reach & Frequency:")
        print(f"    • Total Reach: {metrics['total_reach']:,} unique users")
        print(f"    • Avg Frequency: {metrics['avg_frequency']:.2f} exposures/user")

        print("\n" + "=" * 60)

        return metrics

    def identify_hotspots(self, exposures, top_n=10):
        """Identify geographic hotspots"""
        print(f"\n🔥 Top {top_n} Geographic Hotspots...")

        exposures['lat_rounded'] = exposures['latitude'].round(3)
        exposures['lon_rounded'] = exposures['longitude'].round(3)

        hotspots = exposures.groupby(['lat_rounded', 'lon_rounded']).agg({
            'user_id': ['count', 'nunique']
        })
        hotspots.columns = ['exposures', 'unique_users']
        hotspots = hotspots.sort_values('exposures', ascending=False).head(top_n)

        for idx, (coords, row) in enumerate(hotspots.iterrows(), 1):
            print(f"  {idx:2d}. ({coords[0]:8.3f}, {coords[1]:8.3f}): "
                  f"{row['exposures']:>7,} exposures, {row['unique_users']:>6,} users")

        return hotspots

    def save_results(self, exposures, metrics, output_dir='etl/reports'):
        """Save results to CSV, JSON, and database"""
        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        # 1. Save to database
        print(f"\n💾 Saving exposures to database...")
        self._save_to_database(exposures)

        # 2. Save exposures to CSV (sample if too large)
        if len(exposures) > 1000000:
            print(f"💾 Saving sample CSV (1M of {len(exposures):,})...")
            sample = exposures.sample(n=1000000, random_state=42)
        else:
            sample = exposures

        exposures_file = os.path.join(output_dir, f'exposures_{timestamp}.csv')
        sample[['user_id', 'timestamp', 'latitude', 'longitude',
                'campaign_name', 'play_log_id', 'distance_meters']].to_csv(
            exposures_file, index=False
        )
        print(f"💾 Saved exposures CSV to: {exposures_file}")

        # 3. Save metrics
        import json
        metrics_file = os.path.join(output_dir, f'exposure_metrics_{timestamp}.json')
        with open(metrics_file, 'w') as f:
            json.dump(metrics, f, indent=2, default=str)
        print(f"💾 Saved metrics to: {metrics_file}")

    def _save_to_database(self, exposures):
        """Save exposures to database for dashboard use"""
        conn = sqlite3.connect(self.db_path)

        try:
            # Create exposures table if it doesn't exist
            conn.execute("""
                CREATE TABLE IF NOT EXISTS exposures (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    timestamp DATETIME NOT NULL,
                    latitude REAL NOT NULL,
                    longitude REAL NOT NULL,
                    play_log_id TEXT NOT NULL,
                    campaign_id TEXT NOT NULL,
                    campaign_name TEXT NOT NULL,
                    budget REAL,
                    distance_meters REAL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Clear existing exposures
            conn.execute("DELETE FROM exposures")
            conn.commit()

            # Prepare data for insert with timestamps
            current_time = datetime.now()
            df_to_save = exposures[[
                'user_id', 'timestamp', 'latitude', 'longitude',
                'play_log_id', 'campaign_id', 'campaign_name',
                'budget', 'distance_meters'
            ]].copy()

            # Add Rails timestamp columns
            df_to_save['created_at'] = current_time
            df_to_save['updated_at'] = current_time

            # Save to database in chunks
            chunk_size = 50000
            total_rows = len(df_to_save)

            print(f"  Loading {total_rows:,} exposures into database...")

            for i in range(0, total_rows, chunk_size):
                chunk = df_to_save.iloc[i:i + chunk_size]
                chunk.to_sql('exposures', conn, if_exists='append',
                           index=False, method='multi', chunksize=80)

                progress = min(i + chunk_size, total_rows)
                print(f"\r  Progress: {progress:,}/{total_rows:,} ({progress/total_rows*100:.1f}%)",
                      end='', flush=True)

            print()

            # Create indexes for faster dashboard queries
            print("  Creating indexes...")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_exposures_campaign ON exposures(campaign_name)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_exposures_user ON exposures(user_id)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_exposures_timestamp ON exposures(timestamp)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_exposures_location ON exposures(latitude, longitude)")
            conn.commit()

            print(f"  ✓ Saved {total_rows:,} exposures to database")

        finally:
            conn.close()
def main():
    """Main execution"""
    print("\n" + "=" * 60)
    print(" " * 7 + "TASK 2: EXPOSURE CALCULATION (PARALLEL)")
    print("=" * 60)
    print(f"\nStarted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    calculator = ParallelExposureCalculator()

    # Load data
    movements, play_logs = calculator.load_data()

    # Calculate exposures in parallel
    exposures = calculator.calculate_exposures_parallel(movements, play_logs)

    if len(exposures) == 0:
        print("\n❌ No exposures found.")
        return 1

    # Calculate metrics
    metrics = calculator.calculate_metrics(exposures)

    # Identify hotspots
    hotspots = calculator.identify_hotspots(exposures)

    # Save results
    calculator.save_results(exposures, metrics)

    print("\n" + "=" * 60)
    print(" " * 20 + "✅ COMPLETE!")
    print("=" * 60)
    print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
