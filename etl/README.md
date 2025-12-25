# ETL Pipeline - Campaign Exposure Analytics

## Overview

This ETL (Extract, Transform, Load) pipeline processes campaign exposure analytics data by:
1. Loading raw datasets (movement data, play logs, campaigns)
2. Performing comprehensive data quality checks
3. Cleaning and preprocessing the data
4. Generating quality and cleaning reports
5. Saving cleaned datasets for analysis

## Directory Structure

```
etl/
├── run.py                 # Main ETL pipeline script
├── modules/               # ETL modules
│   ├── __init__.py
│   ├── data_loader.py     # Data loading functionality
│   ├── data_quality.py    # Data quality checks
│   └── data_cleaner.py    # Data cleaning operations
└── reports/               # Generated reports (JSON)
```

## Installation

Install required Python dependencies:

```bash
pip install -r requirements.txt
```

### Required Dependencies
- pandas (>= 2.1.4)
- numpy (>= 1.26.2)
- geopy (>= 2.4.1)
- scipy (>= 1.11.4)
- tabulate (>= 0.9.0)

## Usage

### Running the Complete Pipeline

```bash
python etl/run.py
```

or

```bash
./etl/run.py
```

### Input Files

Place the following CSV files in the `data/` directory:

- **movement_data.csv** (Required)
  - user_id
  - timestamp
  - latitude
  - longitude
  - device_type

- **play_logs.csv** (Required)
  - play_log_id
  - unit_id
  - campaign_id
  - campaign_name
  - play_start_time
  - play_end_time
  - latitude
  - longitude
  - radius_meters
  - budget

- **campaigns.csv** (Optional)
  - campaign_id
  - campaign_name
  - start_date
  - end_date
  - budget
  - target_demographic

### Output Files

After execution, the pipeline generates:

1. **Cleaned Datasets** (`data/cleaned/`)
   - `movement_data_clean.csv`
   - `play_logs_clean.csv`
   - `campaigns_clean.csv`

2. **Reports** (`etl/reports/`)
   - `data_quality_report_YYYYMMDD_HHMMSS.json`
   - `cleaning_report_YYYYMMDD_HHMMSS.json`

## Data Quality Checks

The pipeline performs the following quality checks:

### Movement Data
- ✓ Missing values detection
- ✓ Invalid GPS coordinates (lat/lon range validation)
- ✓ Duplicate user-timestamp pairs
- ✓ Future timestamps
- ✓ Data type consistency
- ✓ Outlier detection (coordinates)

### Play Logs
- ✓ Missing critical fields
- ✓ Invalid time windows (end before start)
- ✓ Invalid GPS coordinates
- ✓ Invalid radius values (<=0)
- ✓ Negative budget values
- ✓ Duplicate play log IDs
- ✓ Outlier detection (radius, budget, coordinates)

### Campaigns
- ✓ Missing campaign IDs
- ✓ Invalid date ranges (end before start)
- ✓ Negative budget values
- ✓ Duplicate campaign IDs

## Data Cleaning Operations

### Movement Data Cleaning
1. Remove rows with missing critical fields (user_id, timestamp)
2. Remove rows with invalid coordinates (outside valid GPS range)
3. Remove rows with missing coordinates
4. Remove future timestamps
5. Remove duplicate user-timestamp pairs
6. Fill missing device_type with 'unknown'
7. Sort by timestamp

### Play Logs Cleaning
1. Remove rows with missing critical fields
2. Remove rows with invalid time windows
3. Fill missing play_end_time (assume 30 second duration)
4. Remove rows with invalid coordinates
5. Remove rows with missing coordinates
6. Remove rows with invalid radius values
7. Fill missing radius with median (or default 100m)
8. Remove rows with negative budget
9. Remove duplicate play log IDs
10. Sort by play_start_time

### Campaigns Cleaning
1. Remove rows with missing campaign_id
2. Remove rows with invalid date ranges
3. Remove rows with negative budget
4. Remove duplicate campaign IDs

## Modules

### DataLoader (`modules/data_loader.py`)

Handles loading CSV files and initial type conversions.

```python
from etl.modules import DataLoader

loader = DataLoader(data_dir='data')
datasets = loader.load_all()
```

### DataQualityChecker (`modules/data_quality.py`)

Performs comprehensive quality checks and generates reports.

```python
from etl.modules import DataQualityChecker

checker = DataQualityChecker()
report = checker.generate_quality_report(datasets)
checker.print_summary()
```

### DataCleaner (`modules/data_cleaner.py`)

Cleans and preprocesses datasets.

```python
from etl.modules import DataCleaner

cleaner = DataCleaner()
cleaned_datasets = cleaner.clean_all(datasets)
```

## Task 1 Deliverables

✅ **Cleaned Datasets**: Ready for exposure calculation analysis
✅ **Data Quality Report**: Comprehensive quality assessment with:
  - Missing value statistics
  - Data type information
  - Date range validations
  - Outlier detection results
  - Specific data issues

✅ **Cleaning Report**: Summary of all cleaning operations performed

## Next Steps

After completing Task 1, proceed to:
- Task 2: Exposure Calculation (calculate user exposures to campaigns)
- Task 3: Dashboard Development (visualize exposure analytics)

## Error Handling

The pipeline includes comprehensive error handling:
- File not found errors with helpful messages
- Data validation errors with specific details
- Traceback for debugging unexpected issues

## Performance Considerations

- Uses pandas for efficient data processing
- Vectorized operations for coordinate validation
- Optimized sorting and deduplication
- Memory usage reporting for large datasets

## Contact & Support

For questions or issues with the ETL pipeline, please refer to the project documentation or contact the development team.
