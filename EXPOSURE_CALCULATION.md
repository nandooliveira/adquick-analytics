# Task 2: Exposure Calculation

## Overview
Calculates ad exposure metrics by matching 4.8M user movements to 344K play logs using parallel processing with spatial and temporal filtering.

## The Challenge
- **Naive approach**: 4.8M × 344K = 1.65 trillion comparisons ❌
- **Our approach**: Parallel processing + smart filtering → efficient calculation ✅

## Implementation

### File
`etl/exposure_calculator.py` - Parallel exposure calculator using multiprocessing

### Usage
```bash
etl/venv/bin/python etl/exposure_calculator.py
```

## Algorithm & Optimizations

### Strategy
```
Split play logs into chunks (one per CPU core)
For each play log in parallel:
  1. Filter movements by time window (FAST)
  2. Apply rough spatial filter (bounding box)
  3. Calculate precise distances for candidates (VECTORIZED)
  4. Filter by radius
  5. Record exposures
Combine results from all workers
```

### Key Optimizations

#### 1. Parallel Processing
- **Why**: Leverage all CPU cores simultaneously
- **Impact**: 5-8x speedup (depends on number of cores)
- **How**: Split 344K play logs across multiple workers

```python
# Use all available CPU cores
n_workers = cpu_count() - 1  # Leave 1 core free
with Pool(processes=n_workers) as pool:
    results = pool.map(worker_func, play_log_chunks)
```

#### 2. Temporal Filtering First
- **Why**: Date comparison is O(1), extremely cheap
- **Impact**: Reduces candidates by ~99.9%
- **Example**: If an ad played for 30 seconds, only movements in those 30 seconds are checked

```python
# Only movements during play window
time_matched = movements[
    (movements['timestamp'] >= play_start_time) &
    (movements['timestamp'] <= play_end_time)
]
```

#### 3. Rough Spatial Filter (Bounding Box)
- **Why**: Simple lat/lng comparison is faster than distance calculation
- **Impact**: Filters out ~80% of candidates before expensive haversine
- **How**: Check if within approximate square around play location

```python
# Quick bounding box check
max_radius_deg = radius_meters / 111000  # ~111km per degree
rough_mask = (
    (abs(lat - play_lat) <= max_radius_deg) &
    (abs(lng - play_lng) <= max_radius_deg)
)
```

#### 4. Vectorized Distance Calculations
- **Why**: NumPy operations are 100x faster than Python loops
- **Impact**: Calculate thousands of distances in milliseconds
- **Formula**: Haversine distance (great circle distance on Earth)

```python
# Calculate all distances at once (vectorized)
distances = haversine_vectorized(
    candidates['latitude'].values,
    candidates['longitude'].values,
    play_log['latitude'],
    play_log['longitude']
)
```

#### 5. Database Storage
- **Why**: Enable fast dashboard queries without reprocessing
- **Impact**: Dashboard can query millions of exposures instantly
- **Features**: Automatic indexing on campaign, user, time, and location

## Performance Expectations

### With Parallel Processing (7 CPU cores)
- **Speed**: ~400-800 play logs/sec (combined across all cores)
- **Time**: ~7-15 minutes for 344K play logs
- **Exposures found**: 100K-1M+ (depending on data overlap)

### Memory Usage
- Each worker needs copy of movements (~640MB)
- 7 workers = ~4.5GB RAM total
- Should work on most modern machines (8GB+ RAM)

## Metrics Calculated

### Required Metrics
1. ✅ **Total Exposures**: Count of all exposure events
2. ✅ **Unique Users Exposed**: Distinct users per campaign
3. ✅ **Exposure Frequency**: Avg exposures per user per campaign
4. ✅ **Geographic Coverage**: Unique lat/lng pairs with exposures
5. ✅ **Temporal Distribution**: Exposures by hour and day of week
6. ✅ **Campaign Efficiency**: Exposures per dollar spent
7. ✅ **Play Log Utilization**: % of play logs that generated exposures

### Bonus Metrics
1. ✅ **Reach**: Total unique users exposed
2. ✅ **Frequency**: Average exposures per reached user
3. ✅ **Hotspots**: Top 10 geographic areas by exposure density

## Output

### Database Table: `exposures`
All exposures are saved to the database with indexes for fast querying:
```sql
CREATE TABLE exposures (
  id, user_id, timestamp, latitude, longitude,
  play_log_id, campaign_id, campaign_name,
  budget, distance_meters, device_type, ...
)
-- Indexes on: campaign_name, user_id, timestamp, location
```

### Files Generated
```
etl/reports/
  ├── exposures_YYYYMMDD_HHMMSS.csv       # Sample of exposure records
  ├── exposure_metrics_YYYYMMDD_HHMMSS.json  # All metrics in JSON
  └── exposure_summary_YYYYMMDD_HHMMSS.txt   # Human-readable summary
```

### Rails Model
```ruby
# Query exposures easily in dashboard
Exposure.by_campaign("Campaign A")
Exposure.unique_users
Exposure.campaign_stats
Exposure.geographic_hotspots(10)
```

## Usage

```bash
# Run exposure calculation (uses all CPU cores)
etl/venv/bin/python etl/exposure_calculator.py
```

## Mathematical Details

### Haversine Distance Formula
Used to calculate great circle distance between two GPS coordinates:

```
d = 2r × arcsin(√(sin²(Δφ/2) + cos φ1 × cos φ2 × sin²(Δλ/2)))

where:
  r = Earth radius (6,371 km)
  φ = latitude in radians
  λ = longitude in radians
  Δ = difference between coordinates
```

### Exposure Criteria
A movement M is exposed to play log P if:

```
TEMPORAL: M.timestamp ∈ [P.play_start_time, P.play_end_time]
AND
SPATIAL: haversine(M.lat, M.lng, P.lat, P.lng) ≤ P.radius_meters
```

## Design Decisions

### Why Parallel Processing?
- Single-threaded would take 45-60 minutes
- Modern CPUs have 4-8 cores that sit idle
- Parallel processing gives 5-8x speedup
- Each play log can be processed independently

### Why Process by Play Log (not by Movement)?
- Play logs (344K) << movements (4.8M)
- Each play log has a time window → natural filter
- Result set size is bounded by movements, not play logs
- Parallelizes easily (split play logs across workers)
- Remaining spatial checks are cheap with vectorization

### Why Save to Database?
- Dashboard can query instantly without reprocessing
- Indexed queries are 1000x faster than scanning CSV
- Enables complex filtering and aggregations
- Rails model provides clean API for dashboard

## Next Steps

After exposure calculation completes:

1. **Verify Results**
   ```bash
   rails console
   > Exposure.count
   > Exposure.campaign_stats
   ```

2. **Build Dashboard (Task 3)**
   - Use `Exposure` model for all queries
   - Create visualizations (charts, maps, tables)
   - Interactive filters by campaign, time, location

3. **Performance Tips**
   - All queries will be fast (indexed)
   - Use `campaign_stats` for aggregations
   - Geographic queries use lat/lng index


## Testing

Run on sample data first:
```python
# Test with first 1000 play logs
play_logs_sample = play_logs.head(1000)
exposures = calculator.calculate_exposures_optimized(movements, play_logs_sample)
```

## Next Steps (Task 3)
Use the exposure data to build an interactive dashboard with:
- Campaign performance KPIs
- Geographic heatmaps
- Time-series trends
- User segmentation analysis
