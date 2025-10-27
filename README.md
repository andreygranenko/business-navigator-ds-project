# 🗺️ Navigator for Entrepreneur - Riga Coffee Shop Analysis

A data science project to help entrepreneurs find the best location in Riga to open a specialty coffee shop by analyzing competition, traffic generators, and district characteristics.

## 🎯 Project Goal

Help "Janis" decide where to open his specialty coffee shop by answering:
- Where is competition highest/lowest?
- Which districts have high foot traffic potential?
- What factors make cafes successful in Riga?
- What are the best 3 districts for a new specialty coffee shop?

## 📊 Data Collected (Complete ✅)

### 1. Cafes (448 total)
- **File:** `riga_cafes_enriched_20251026_113656.csv`
- **Source:** Google Places API
- **Fields:** name, address, coordinates, rating, reviews, website, phone, opening hours, types, etc.

### 2. Points of Interest (4,710 total)
- **File:** `riga_pois_20251026_122518.csv`
- **Categories:** Business centers, universities, tourist attractions, parks, transport hubs
- **Individual files available for each category**

### 3. District Boundaries (58 districts)
- **File:** `riga_districts.geojson`
- **Source:** OpenStreetMap Nominatim
- **Coverage:** All major Riga neighborhoods (Centrs, Vecrīga, Āgenskalns, Teika, etc.)

### 4. District Analysis
- **Cafes with Districts:** `cafes_with_districts_20251027_001410.csv` (290 assigned)
- **District Statistics:** `district_statistics_20251027_001410.csv` (44 districts with cafes)

## 🗺️ Visualizations

Interactive HTML maps (open in browser):
- `map_district_boundaries.html` - District boundaries colored by cafe density
- `map_cafes_by_district.html` - All cafes colored by district
- `map_cafe_density_heatmap.html` - Competition heat map
- `map_top_districts.html` - Highlights top districts by metrics

## 🚀 Quick Start

### 1. Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Configure API key (if collecting new data)
# Copy config.example.txt to config.txt and add your Google Places API key
```

### 2. View Existing Data
```bash
# Open any map in your browser
start map_district_boundaries.html

# Or load data in Python/Jupyter
import pandas as pd
cafes = pd.read_csv('riga_cafes_enriched_20251026_113656.csv')
districts = pd.read_csv('district_statistics_20251027_001410.csv')
```

### 3. Re-collect Data (Optional)
```bash
# Collect cafes (takes ~30 min)
python collect_cafes.py

# Collect POIs (takes ~45 min)
python collect_pois.py

# Get district boundaries (takes ~5 min)
python get_districts.py

# Analyze and assign districts
python analyze_districts.py

# Create maps
python create_district_maps.py
```

## 📂 Project Structure

```
business-navigator/
├── 📊 DATA FILES
│   ├── riga_cafes_enriched_*.csv          # 448 cafes with full details
│   ├── riga_pois_*.csv                    # 4,710 POIs (all categories)
│   ├── riga_business_centers_*.csv        # Business centers only
│   ├── riga_universities_*.csv            # Universities only
│   ├── riga_parks_*.csv                   # Parks only
│   ├── riga_tourist_attractions_*.csv     # Tourist spots only
│   ├── riga_transport_hubs_*.csv          # Transport hubs only
│   ├── riga_districts.geojson             # 58 district boundaries
│   ├── cafes_with_districts_*.csv         # Cafes assigned to districts
│   └── district_statistics_*.csv          # Aggregated district stats
│
├── 🗺️ MAPS
│   ├── map_district_boundaries.html       # District overview
│   ├── map_cafes_by_district.html         # Cafe distribution
│   ├── map_cafe_density_heatmap.html      # Competition heat map
│   └── map_top_districts.html             # Top districts highlighted
│
├── 🛠️ SCRIPTS
│   ├── collect_cafes.py                   # Collect cafe data
│   ├── collect_pois.py                    # Collect POI data
│   ├── get_districts.py                   # Get district boundaries
│   ├── analyze_districts.py               # Spatial analysis
│   └── create_district_maps.py            # Generate visualizations
│
├── 📓 NOTEBOOKS
│   └── example_analysis.ipynb             # Starter template
│
└── 📋 DOCUMENTATION
    ├── README.md                           # This file
    ├── PROJECT_PLAN.md                     # Complete project roadmap
    ├── requirements.txt                    # Python dependencies
    └── config.example.txt                  # API key template
```

## 🔬 Next Steps: Data Science Analysis

See **`PROJECT_PLAN.md`** for detailed roadmap including:

### Phase 2: Your Data Science Work
1. **Feature Engineering** - Create competition & traffic features
2. **EDA** - Explore patterns and correlations
3. **Clustering** - Find district "types" (Business Hub, Tourist Center, etc.)
4. **Regression** - Predict what makes cafes successful
5. **Recommendations** - Identify top 3 districts for specialty coffee

### Phase 3: Web Product (Optional)
- Interactive dashboard for exploring recommendations
- District "passport" with detailed analytics
- Recommendation engine

## 📈 Key Insights (Preliminary)

### Top Districts by Cafe Count:
1. **Centrs** - 31 cafes (avg rating: 4.40)
2. **Teika** - 28 cafes (avg rating: 4.30)
3. **Imanta** - 18 cafes (avg rating: 4.01)

### Top Districts by Quality:
1. **Āgenskalns** - 4.52 avg rating (14 cafes, 64% excellent)
2. **Zolitūde** - 4.50 avg rating (6 cafes)
3. **Šķirotava** - 4.47 avg rating (9 cafes)

### Opportunity Zones (Low Competition + High Quality):
- **Mangaļsala** - 4 cafes, 4.75 avg rating
- **Brasa** - 3 cafes, 4.73 avg rating
- **Berģi** - 3 cafes, 4.70 avg rating

## 🛠️ Technologies Used

- **Data Collection:** Google Places API, OpenStreetMap Nominatim
- **Data Processing:** pandas, geopandas, shapely
- **Visualization:** folium (interactive maps), matplotlib, seaborn
- **Geospatial:** pyproj, geopy
- **ML (planned):** scikit-learn (clustering, regression)

## 📊 Data Quality

- **Cafe Coverage:** 448 cafes collected (estimated 90%+ coverage of Riga)
- **Field Completeness:** 
  - Ratings: 100%
  - Reviews: 100%
  - Addresses: 100%
  - Websites: 58%
  - Phone numbers: 65%
- **District Assignment:** 290/448 cafes (65%) assigned to 44 districts
- **POI Coverage:** 4,710 POIs across 5 categories

## 🎓 Learning Outcomes

This project demonstrates:
- Web scraping and API integration
- Geospatial data analysis
- Feature engineering for ML
- Unsupervised learning (clustering)
- Supervised learning (regression)
- Data visualization and storytelling
- Business problem solving with data science

## 📝 License

This is an educational project. Data sourced from Google Places API and OpenStreetMap.

## 🤝 Contributing

This is a personal learning project, but suggestions are welcome!

---

**Status:** ✅ Data collection complete | 🔬 Data science analysis in progress

For detailed next steps and learning plan, see **`PROJECT_PLAN.md`**
