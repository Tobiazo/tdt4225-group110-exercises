# Porto Taxi Dataset - EDA Analysis

This repository contains comprehensive Exploratory Data Analysis (EDA) scripts for the Porto taxi trajectory dataset.

## 📊 Dataset Overview

The Porto taxi dataset contains over 1.7 million taxi trips from Porto, Portugal, with GPS trajectories and trip metadata. Each trip includes:

- **TRIP_ID**: Unique identifier for each trip
- **CALL_TYPE**: Origin of request (A=Central, B=Taxi Stand, C=Street)
- **ORIGIN_CALL/ORIGIN_STAND**: Call or stand identifiers
- **TAXI_ID**: Unique taxi identifier
- **TIMESTAMP**: Trip start time (Unix timestamp)
- **DAY_TYPE**: Day classification (A=Holiday, B=Normal, C=Holiday Eve)
- **MISSING_DATA**: Boolean indicating incomplete trajectories
- **POLYLINE**: GPS trajectory as [longitude, latitude] coordinates

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run EDA Analysis

**Option A: Quick Analysis (Recommended for first run)**
```bash
python porto_eda_quick.py
```

**Option B: Comprehensive Analysis**
```bash
python porto_eda.py
```

**Option C: Demo (Interactive)**
```bash
python demo_eda.py
```

## 📁 Files Description

### EDA Scripts
- **`porto_eda.py`** - Comprehensive EDA with full feature set
  - Advanced trajectory analysis
  - Detailed statistical analysis
  - Multiple visualization types
  - Configurable sampling for large datasets

- **`porto_eda_quick.py`** - Streamlined EDA for quick insights
  - Essential analysis only
  - Faster execution
  - Memory efficient
  - Good for initial exploration

- **`demo_eda.py`** - Demonstration script
  - Dependency checking
  - Usage examples
  - Error handling

### Database Integration
- **`DbConnector.py`** - Original database connector
- **`DbConnector_Docker.py`** - Docker-compatible connector with environment variables

### Docker Setup
- **`docker-compose.yml`** - MySQL 8.0.39 database setup
- **`Dockerfile`** - Python application container
- **`setup.sh`** - Automated Docker setup script
- **`README_DOCKER.md`** - Docker usage documentation

## 📈 Analysis Features

### Temporal Analysis
- **Hourly patterns** - Peak hours and daily rhythms
- **Daily patterns** - Weekday vs weekend analysis
- **Seasonal trends** - Long-term temporal changes
- **Time series visualization** - Trip volume over time

### Geographic Analysis
- **Trajectory analysis** - GPS path characteristics
- **Distance distributions** - Trip length patterns
- **Duration analysis** - Time spent traveling
- **Route complexity** - Number of GPS points per trip

### Operational Analysis
- **Call type distribution** - How trips are initiated
- **Taxi fleet analysis** - Activity patterns per taxi
- **Stand utilization** - Popular pickup locations
- **Service patterns** - Operational insights

### Data Quality Assessment
- **Missing data analysis** - Incomplete trajectory identification
- **Data completeness** - Coverage and reliability metrics
- **Outlier detection** - Unusual patterns and anomalies

## 📊 Generated Outputs

### Visualizations
- **`porto_temporal_analysis.png`** - Time-based patterns
- **`porto_call_type_analysis.png`** - Call types and taxi behavior
- **`porto_trajectory_analysis.png`** - GPS trajectory characteristics
- **`porto_quick_eda.png`** - Summary dashboard

### Statistical Reports
- Comprehensive console output with key metrics
- Summary statistics for all major aspects
- Data quality assessments
- Key insights and recommendations

## ⚙️ Configuration Options

### Sample Size Control
For large dataset analysis, you can control memory usage:

```python
# In porto_eda.py
SAMPLE_SIZE = 50000  # Set to None for full dataset

# In porto_eda_quick.py  
analyze_porto_dataset(sample_size=25000)
```

### Analysis Customization
```python
# Modify analysis parameters
class PortoTaxiEDA:
    def __init__(self, file_path='porto.csv', sample_size=None):
        # Custom configuration here
```

## 🐳 Docker Integration

Run the analysis in a containerized environment:

```bash
# Setup MySQL database and Python environment
./setup.sh

# Run EDA in container
docker-compose exec python-app python porto_eda_quick.py
```

## 📋 Requirements

### Python Packages
- pandas >= 2.1.3
- numpy >= 1.24.3
- matplotlib >= 3.8.2
- seaborn >= 0.13.0
- mysql-connector-python >= 8.0.33
- haversine >= 2.8.1
- tabulate >= 0.9.0

### System Requirements
- Python 3.8+
- 4GB+ RAM (for full dataset analysis)
- 2GB+ disk space (for visualizations and cache)

## 🔍 Example Usage

### Basic Analysis
```python
from porto_eda_quick import analyze_porto_dataset

# Quick analysis with 10,000 trips
analyze_porto_dataset(sample_size=10000)
```

### Advanced Analysis
```python
from porto_eda import PortoTaxiEDA

# Full-featured analysis
eda = PortoTaxiEDA(file_path='porto.csv', sample_size=100000)
eda.run_full_analysis()
```

### Database Integration
```python
from DbConnector_Docker import DbConnector

# Connect to database (works with Docker or local MySQL)
db = DbConnector()
# Your database operations here
db.close_connection()
```

## 📊 Key Insights Expected

The analysis typically reveals:

1. **Clear temporal patterns** - Rush hours, weekend differences
2. **Dominant street pickups** - Most trips start from street hails
3. **Fleet heterogeneity** - Large variation in taxi activity
4. **Urban mobility patterns** - Concentration in city center
5. **Data quality variations** - Some incomplete trajectories

## 🛠️ Troubleshooting

### Memory Issues
```bash
# Use smaller sample sizes
python -c "from porto_eda_quick import analyze_porto_dataset; analyze_porto_dataset(sample_size=5000)"
```

### Missing Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Large File Handling
```bash
# Check file size
ls -lh porto.csv

# For very large files, use streaming analysis
head -1000 porto.csv > porto_sample.csv
```

## 📚 Additional Resources

- **TDT4225 Course Materials** - Assignment specifications
- **Porto Dataset Documentation** - Original dataset description
- **Docker Documentation** - Container setup details

## 🤝 Contributing

This is an academic project for TDT4225 Assignment 2. Improvements and optimizations are welcome.

## 📄 License

Academic use only - TDT4225 Assignment 2

---

**Happy Analyzing! 🚕📊**