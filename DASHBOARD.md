# Task 3: Interactive Dashboard

## 🎯 Overview

An interactive analytics dashboard built with Rails showcasing exposure analytics, campaign performance, geographic distribution, and user insights.

## 📊 Dashboard Features

### 1. Campaign Overview
- **Total Exposures by Campaign** - Bar chart showing exposure counts
- **Campaign Efficiency** - Bar chart of exposures per dollar spent
- **Play Log Timeline** - Line chart showing when ads were actively playing

### 2. Geographic Visualization
- **Interactive Map** - Leaflet map showing:
  - Play log locations with coverage radius circles
  - Exposure location points (sampled for performance)
  - Color-coded by campaign
  - Interactive tooltips with details
  - Legend for campaign identification

### 3. Temporal Analysis
- **Time Series** - Daily exposures over time
- **Hourly Distribution** - Area chart showing exposure patterns by hour
- **Exposures per User** - Histogram distribution

### 4. User Insights
- **Top 10 Users** - Table showing users with most exposures
- **Device Type Breakdown** - Pie chart (if device data available)

### 5. Interactive Filters
- **Campaign Filter** - Multi-select to filter by specific campaigns
- **Date Range Filter** - Start and end date pickers
- **Apply/Clear Buttons** - Apply filters or reset to view all data

## 🚀 How to Run the Dashboard

### Prerequisites
Make sure you have completed Tasks 1 & 2:
```bash
# 1. Run ETL to load data
cd etl
./venv/bin/python run.py

# 2. Run exposure calculator
./venv/bin/python exposure_calculator.py
```

### Start the Dashboard

```bash
# From project root
bin/rails server
```

The dashboard will be available at:
**http://localhost:3000/dashboard**

### Stop the Server
Press `Ctrl+C` in the terminal

## 🎨 Dashboard Components

### Key Metrics (Top Cards)
- Total Exposures
- Unique Users (with average frequency)
- Number of Campaigns
- Date Range of data

### Visualizations

1. **Campaign Performance**
   - Column chart: Total exposures per campaign
   - Bar chart: Campaign efficiency (ROI metric)

2. **Time-based Analysis**
   - Line chart: Daily exposure trends
   - Area chart: Hourly patterns (24-hour view)
   - Histogram: User exposure distribution

3. **Geographic Map**
   - Coverage circles show play log radius
   - Dots represent actual exposure locations
   - Color-coded by campaign
   - Click markers for details
   - Zoom and pan controls

4. **Play Log Timeline**
   - Shows active advertising periods
   - Helps correlate ad placements with exposures

5. **User Rankings**
   - Table of top 10 most-exposed users
   - Sortable and scannable

## 🔍 Using Filters

### Filter by Campaign
1. Click the **Campaigns** multi-select box
2. Hold `Cmd` (Mac) or `Ctrl` (Windows) to select multiple
3. Click **Apply Filters**

### Filter by Date Range
1. Select **Start Date** using date picker
2. Select **End Date**
3. Click **Apply Filters**

### Clear Filters
Click **Clear** button to reset all filters and view complete dataset

## 🛠️ Technical Implementation

### Stack
- **Backend**: Ruby on Rails 8.0
- **Charts**: Chartkick + Chart.js
- **Maps**: Leaflet.js
- **Styling**: Custom CSS with gradient header
- **Data**: SQLite with 1.7M+ exposure records

### Performance Optimizations
- Map shows sampled exposure points (every nth point) for performance
- Geographic data limited to 5,000 records for initial load
- User histogram limited to 1,000 users
- Indexes on key columns (campaign_name, timestamp, location)

### Data Sources
- **Exposures table**: Main analytics data
- **Play Logs table**: Ad placement information
- **Campaigns table**: Campaign metadata

## 📈 Metrics Explained

### Total Exposures
Count of all user-ad interactions where user was within play log radius

### Unique Users
Number of distinct users who had at least one exposure

### Campaign Efficiency
Calculated as: `Total Exposures / Campaign Budget`
Higher values indicate better ROI

### Exposure Frequency
Average number of exposures per user: `Total Exposures / Unique Users`

### Geographic Coverage
Number of unique locations (rounded to 4 decimal places)

### Play Log Utilization
Percentage of play logs that generated at least one exposure

## 🎯 Key Insights from Current Data

Based on the exposure calculation results:

- **1,746,081 total exposures** across 4 campaigns
- **5,000 unique users** reached
- **Average frequency**: 349 exposures per user
- **Peak time**: 21:00 (9 PM) with 82,836 exposures
- **Peak day**: Thursday with 261,811 exposures
- **Best efficiency**: Holiday Special at 10.69 exposures/$
- **Geographic hotspots**: Concentrated around Times Square area (40.75, -73.99)

## 🔗 Navigation

- Root page: `/` - Welcome page
- Dashboard: `/dashboard` - Main analytics dashboard

## 📝 Notes

- Dashboard uses responsive design for different screen sizes
- All charts are interactive with hover tooltips
- Map requires internet connection for tile loading
- Filters persist in URL for sharing specific views
- Data updates in real-time when filters are applied

## 🐛 Troubleshooting

### Dashboard shows no data
- Ensure exposure calculator has run successfully
- Check that exposures table has records: `bin/rails console` then `Exposure.count`

### Charts not loading
- Check browser console for JavaScript errors
- Ensure importmap is properly configured
- Verify internet connection for CDN resources

### Map not displaying
- Check browser console for Leaflet errors
- Verify exposure locations are valid coordinates
- Ensure OpenStreetMap tiles can be loaded

### Performance issues
- Reduce map sample size in controller if needed
- Add more indexes to database
- Consider caching for expensive queries

## 🚀 Future Enhancements

Potential improvements for production deployment:

1. **Caching**: Add Rails caching for expensive aggregations
2. **Export**: CSV/PDF export functionality
3. **Real-time**: WebSocket updates for live data
4. **Drill-down**: Click charts to filter/drill deeper
5. **Comparison**: Compare campaigns side-by-side
6. **Predictions**: ML-based exposure forecasting
7. **Alerts**: Set thresholds for campaign performance
8. **Mobile**: Optimize for mobile devices
9. **Authentication**: Add user login/permissions
10. **API**: REST API for programmatic access
