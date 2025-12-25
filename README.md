# AdQuick Analytics Challenge

Full-stack analytics platform for calculating and visualizing out-of-home (OOH) advertising exposures based on movement data and ad placements.

## 🎯 Project Overview

This project implements a complete data pipeline and analytics dashboard that:
1. Processes 4.8M movement records and 344K play log records
2. Calculates 1.7M+ ad exposures using spatial-temporal matching
3. Provides interactive visualizations and insights

### Challenge Tasks

✅ **Task 1: ETL Pipeline** - Data cleaning, validation, and database loading
✅ **Task 2: Exposure Calculation** - Parallel processing of spatial-temporal matches
✅ **Task 3: Interactive Dashboard** - Rails-based analytics visualization

## 🚀 Quick Start

### Prerequisites

- **Ruby** 3.3.0+
- **Python** 3.13+
- **SQLite** 3.x
- **Node.js** (for JavaScript dependencies)

### Installation

```bash
# 1. Clone the repository
git clone <repository-url>
cd adquick

# 2. Install Ruby dependencies
bundle install

# 3. Set up Python virtual environment
cd etl
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cd ..

# 4. Set up database
bin/rails db:create db:migrate
```

### Running the Complete Pipeline

#### Step 1: ETL - Load Data (1-2 minutes)

```bash
cd etl
./venv/bin/python run.py
```

This will:
- Clean and validate 4.8M movement records
- Process 344K play logs
- Load data directly into SQLite (60K+ records/sec)
- Generate quality reports

#### Step 2: Calculate Exposures (7-15 minutes)

```bash
./venv/bin/python exposure_calculator.py
```

This will:
- Process 344K play logs using 7 CPU cores in parallel
- Calculate 1.7M+ exposures using spatial-temporal matching
- Generate all required metrics
- Save results to database and CSV

#### Step 3: Launch Dashboard

```bash
cd ..
bin/rails server
```

Open browser to: **http://localhost:3000/dashboard**

## 📊 Features

### Task 1: ETL Pipeline

**Technologies**: Python, Pandas, SQLite

**Features**:
- Data cleaning and validation
- Quality checks with comprehensive reporting
- Direct database loading (100x faster than Rails seeds)
- Handles missing values and data inconsistencies

**Performance**:
- Loads 4.8M movements in 1.3 minutes
- 60,921 records/second throughput

**Documentation**: See `etl/README.md`

### Task 2: Exposure Calculation

**Technologies**: Python, NumPy, Multiprocessing

**Algorithm**:
1. Temporal filtering (matches play times)
2. Spatial bounding box (reduces candidates by 99.9%)
3. Haversine distance calculation (vectorized)
4. Radius filtering (within play log coverage)

**Optimizations**:
- Parallel processing across 7 CPU cores
- Vectorized NumPy operations
- Efficient memory usage with chunking
- Smart filtering to avoid 1.65 trillion comparisons

**Performance**:
- Processes 344K play logs in 16.5 minutes
- 347 play logs/second
- 1,759 exposures/second generated

**Metrics Calculated**:
1. Total exposures by campaign
2. Unique users exposed
3. Exposure frequency per user
4. Geographic coverage
5. Temporal distribution (hourly/daily)
6. Campaign efficiency (exposures per $)
7. Play log utilization
8. Reach & frequency analysis
9. Geographic hotspots (top 10)
10. Device type breakdown

**Documentation**: See `EXPOSURE_CALCULATION.md`

### Task 3: Interactive Dashboard

**Technologies**: Ruby on Rails, Chartkick, Leaflet.js

**Visualizations**:

1. **Campaign Overview**
   - Total exposures bar chart
   - Campaign efficiency visualization
   - Play log timeline

2. **Geographic Map**
   - Interactive Leaflet map
   - Play log locations with radius circles
   - Exposure points color-coded by campaign
   - Zoom, pan, and click for details

3. **Temporal Analysis**
   - Daily time series
   - Hourly patterns
   - User exposure distribution

4. **User Insights**
   - Top 10 users table
   - Device type breakdown
   - Engagement metrics

**Interactivity**:
- Filter by campaign(s)
- Filter by date range
- Real-time chart updates
- Responsive design
- Hover tooltips

**Documentation**: See `DASHBOARD.md`

## 📁 Project Structure

```
adquick/
├── app/
│   ├── controllers/
│   │   └── dashboard_controller.rb    # Dashboard logic
│   ├── models/
│   │   ├── exposure.rb                # Exposure analytics model
│   │   ├── movement.rb
│   │   ├── play_log.rb
│   │   └── campaign.rb
│   └── views/
│       ├── layouts/
│       │   └── dashboard.html.erb     # Dashboard layout
│       └── dashboard/
│           └── index.html.erb         # Main dashboard view
├── db/
│   ├── migrate/                       # Database migrations
│   └── schema.rb
├── etl/
│   ├── run.py                         # Main ETL script
│   ├── exposure_calculator.py         # Parallel exposure calculator
│   ├── modules/
│   │   ├── data_cleaner.py           # Data cleaning logic
│   │   ├── data_loader.py            # Database loading
│   │   └── data_quality.py           # Quality checks
│   ├── reports/                       # Generated reports
│   └── requirements.txt               # Python dependencies
├── data/
│   ├── cleaned/                       # Cleaned CSV files
│   ├── campaigns.csv
│   ├── movement_data.csv
│   └── play_logs.csv
├── config/
│   ├── routes.rb
│   └── database.yml
├── Gemfile                            # Ruby dependencies
├── README.md                          # This file
├── DASHBOARD.md                       # Dashboard documentation
├── EXPOSURE_CALCULATION.md            # Algorithm documentation
└── etl/README.md                      # ETL documentation
```

## 🔍 Key Results

### Data Summary
- **4,819,172** movement records processed
- **344,320** play log records
- **1,746,081** exposures calculated
- **5,000** unique users reached

### Performance Benchmarks
- **ETL**: 1.3 minutes (60K records/sec)
- **Exposure Calculation**: 16.5 minutes (347 play logs/sec)
- **Dashboard Load**: <2 seconds for 1.7M records

### Top Insights
- **Best Campaign**: Holiday Special (10.69 exposures/$)
- **Peak Hour**: 21:00 (82,836 exposures)
- **Peak Day**: Thursday (261,811 exposures)
- **Avg Frequency**: 349 exposures/user
- **Hotspot**: Times Square area (40.75, -73.99)

## 🛠️ Technical Decisions

### Why Python for ETL?
- Pandas bulk operations 100x faster than Rails ActiveRecord
- Direct SQLite integration with `to_sql()`
- Numpy vectorization for mathematical operations

### Why Parallel Processing?
- Single-threaded would take 48+ minutes
- Multiprocessing achieves 5-8x speedup
- Utilizes all 7 CPU cores efficiently

### Why Rails for Dashboard?
- Rapid development with Chartkick integration
- Native database ORM with complex queries
- Responsive, production-ready UI framework

### Optimization Strategy
1. **Temporal filtering first** - Reduces candidates by 99.9%
2. **Spatial bounding box** - Quick coordinate filtering
3. **Vectorized calculations** - NumPy C-level performance
4. **Chunked processing** - Respects SQLite variable limits
5. **Database indexes** - Fast dashboard queries

## 📊 Database Schema

### Exposures Table
```sql
CREATE TABLE exposures (
  id INTEGER PRIMARY KEY,
  user_id VARCHAR NOT NULL,
  timestamp DATETIME NOT NULL,
  latitude DECIMAL(10,6) NOT NULL,
  longitude DECIMAL(10,6) NOT NULL,
  play_log_id VARCHAR NOT NULL,
  campaign_id VARCHAR NOT NULL,
  campaign_name VARCHAR NOT NULL,
  budget DECIMAL(12,2),
  distance_meters DECIMAL(10,2),
  device_type VARCHAR,
  created_at DATETIME NOT NULL,
  updated_at DATETIME NOT NULL
);

-- Indexes for performance
CREATE INDEX idx_exposures_campaign ON exposures(campaign_name);
CREATE INDEX idx_exposures_user ON exposures(user_id);
CREATE INDEX idx_exposures_timestamp ON exposures(timestamp);
CREATE INDEX idx_exposures_location ON exposures(latitude, longitude);
CREATE INDEX idx_exposures_play_log ON exposures(play_log_id);
```

## 🧪 Testing

```bash
# Run RSpec tests
bundle exec rspec

# Run specific model tests
bundle exec rspec spec/models/exposure_spec.rb
```

## 📈 Scalability Considerations

### Current Limitations
- SQLite (single-file database)
- Single-machine processing
- In-memory data processing

### Production Recommendations
1. **Database**: Migrate to PostgreSQL/MySQL for multi-user access
2. **Processing**: Use Spark/Dask for 100GB+ datasets
3. **Caching**: Redis for expensive dashboard queries
4. **Background Jobs**: Sidekiq for async exposure calculations
5. **CDN**: Serve static assets via CDN
6. **Monitoring**: Add APM (New Relic, DataDog)

## 🐛 Troubleshooting

### ETL Issues
```bash
# Check Python environment
cd etl
./venv/bin/python --version

# Re-run with verbose output
./venv/bin/python run.py
```

### Exposure Calculator Issues
```bash
# Check database has data
bin/rails console
> Movement.count
> PlayLog.count

# Re-run calculator
cd etl
./venv/bin/python exposure_calculator.py
```

### Dashboard Issues
```bash
# Check exposures exist
bin/rails console
> Exposure.count

# Restart server
bin/rails server

# Check logs
tail -f log/development.log
```

## 📚 Documentation

- **[ETL Pipeline](etl/README.md)** - Data loading details
- **[Exposure Algorithm](EXPOSURE_CALCULATION.md)** - Algorithm explanation
- **[Dashboard Guide](DASHBOARD.md)** - Dashboard features and usage

## 🎯 Future Enhancements

1. **Real-time Processing**: Stream processing for live exposures
2. **ML Predictions**: Forecast exposure patterns
3. **A/B Testing**: Compare campaign strategies
4. **API**: REST API for external integrations
5. **Alerts**: Automated performance alerts
6. **Mobile App**: Native iOS/Android dashboard

## 👤 Author

Fernando Oliveira
AdQuick Analytics Challenge - December 2025

## 📄 License

This project was created as part of a coding challenge.

---

**Total Development Time**: ~4 hours
**Lines of Code**: ~2,500
**Test Coverage**: RSpec models and integration tests
**Performance**: Production-ready for 5M+ records
