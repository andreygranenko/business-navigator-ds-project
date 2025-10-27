# 🗺️ NAVIGATOR FOR ENTREPRENEUR - PROJECT PLAN

## 🎯 Mission
Help entrepreneur "Janis" decide where in Riga to open a specialty coffee shop by analyzing competition, traffic, and district characteristics.

---

## ✅ PHASE 1: DATA COLLECTION (COMPLETED)

### What We Have:
1. **Cafe Data** ✅
   - File: `riga_cafes_enriched_20251026_113656.csv`
   - 448 cafes with full details (name, address, rating, reviews, website, phone, etc.)
   - Collected using Google Places API with grid search for full coverage

2. **POI Data (Traffic Generators)** ✅
   - File: `riga_pois_20251026_122518.csv`
   - 4,710 points of interest including:
     - Business centers
     - Universities (SSE Riga, LU, RTU, etc.)
     - Tourist attractions
     - Parks
     - Transport hubs
   - Individual category files also available

3. **District Boundaries** ✅
   - File: `riga_districts.geojson`
   - 58 Riga neighborhoods with proper polygon boundaries
   - Includes all major districts (Centrs, Vecrīga, Āgenskalns, Teika, etc.)

4. **District Analysis** ✅
   - File: `cafes_with_districts_20251027_001410.csv` (cafes assigned to districts)
   - File: `district_statistics_20251027_001410.csv` (aggregated statistics)
   - 290 cafes assigned to districts (65%)
   - 44 districts with cafes

5. **Visualization** ✅
   - 4 interactive HTML maps created
   - District boundaries, cafe distribution, density heatmaps

---

## 🔬 PHASE 2: DATA SCIENCE (YOUR WORK - I'LL GUIDE)

This is where YOU practice and learn! I'll help you understand concepts, but you'll do the implementation.

### Step 1: Feature Engineering 🛠️
**Goal:** Create meaningful features for ML models

**What to Create:**
1. **Competition Features** (per district):
   - `cafe_density` = cafes per km²
   - `avg_competitor_rating` = average rating of all cafes
   - `high_quality_competitors` = count of cafes with rating > 4.5
   - `total_reviews` = sum of all reviews (popularity indicator)

2. **Traffic Features** (per district):
   - `business_center_count` = number of offices
   - `university_count` = number of universities
   - `attraction_count` = tourist spots
   - `park_count` = parks
   - `transport_hub_count` = major transport nodes
   - `total_poi_score` = weighted sum of all POIs

3. **Proximity Features** (for each cafe):
   - `distance_to_nearest_business_center` = meters
   - `distance_to_nearest_university` = meters
   - `distance_to_nearest_park` = meters
   - `competitors_within_500m` = count of cafes in 500m radius
   - `avg_competitor_rating_500m` = average rating of nearby competitors

**Tools to Use:**
- `geopandas` for spatial operations (distance calculations, spatial joins)
- `pandas` for data manipulation
- `numpy` for calculations

**Key Concepts:**
- **Spatial Join:** Counting POIs within each district polygon
- **Distance Calculation:** Using `geopy.distance` or `shapely` geometry methods
- **Buffer:** Creating 500m radius around each cafe to find nearby competitors

---

### Step 2: Exploratory Data Analysis (EDA) 📊
**Goal:** Understand patterns in the data

**What to Explore:**
1. **Distribution Analysis:**
   - Histogram of cafe ratings
   - Distribution of cafes per district
   - Correlation between features (heatmap)

2. **Relationships:**
   - Does high competition = lower ratings? (scatter plot)
   - Do business centers = more cafes? (correlation)
   - Which POI types correlate with high-rated cafes?

3. **Geographic Patterns:**
   - Where are the highest-rated cafes? (map)
   - Where is competition highest? (heatmap)
   - Where are "opportunity zones"? (low competition + high traffic)

**Tools to Use:**
- `matplotlib` / `seaborn` for visualizations
- `pandas.describe()` for statistics
- `folium` for interactive maps (you already have examples!)

**Output:**
- Jupyter notebook with visualizations and insights
- Document your findings: "What makes a cafe successful in Riga?"

---

### Step 3: Clustering Model 🎯
**Goal:** Find "types" of districts

**Algorithm:** K-Means Clustering

**Features to Use:**
- `cafe_density`
- `avg_competitor_rating`
- `business_center_count`
- `university_count`
- `attraction_count`
- `park_count`

**Process:**
1. **Normalize features** (StandardScaler) - all features should be on same scale
2. **Choose K** (number of clusters) - try 3-5, use elbow method
3. **Fit K-Means model**
4. **Interpret clusters** - what makes each cluster unique?

**Expected Clusters:**
- **Cluster 1:** "Tourist/Bar Center" (Vecrīga) - high competition, high attractions
- **Cluster 2:** "Business Hub" (Centrs, Skanste) - many offices, high demand
- **Cluster 3:** "Student/Hipster" (Āgenskalns) - universities, specialty coffee culture
- **Cluster 4:** "Residential" (Pļavnieki) - low competition, local demand

**Tools:**
- `sklearn.cluster.KMeans`
- `sklearn.preprocessing.StandardScaler`

**Visualization:**
- Map with districts colored by cluster
- Cluster profiles (bar charts showing average features per cluster)

---

### Step 4: Regression Model 📈
**Goal:** Predict what makes a cafe successful (high rating)

**Algorithm:** Linear Regression (or Random Forest for better results)

**Target Variable (Y):**
- `cafe_rating` (what we want to predict)

**Features (X):**
- `competitors_within_500m`
- `avg_competitor_rating_500m`
- `distance_to_nearest_business_center`
- `distance_to_nearest_park`
- `district_cafe_density`
- `district_business_center_count`
- etc.

**Process:**
1. **Prepare data:** Remove cafes without ratings, handle missing values
2. **Split data:** 80% train, 20% test
3. **Train model:** Fit on training data
4. **Evaluate:** R² score, RMSE on test data
5. **Interpret:** Which features are most important?

**Key Insights to Find:**
- Does proximity to business centers increase ratings?
- Does high competition hurt or help ratings?
- Are parks important for specialty coffee shops?

**Tools:**
- `sklearn.linear_model.LinearRegression`
- `sklearn.ensemble.RandomForestRegressor` (more powerful)
- `sklearn.model_selection.train_test_split`
- `sklearn.metrics` for evaluation

**Visualization:**
- Feature importance chart
- Actual vs Predicted ratings scatter plot
- Residual plot

---

## 🌐 PHASE 3: WEB PRODUCT (OPTIONAL - ADVANCED)

**Goal:** Create interactive tool for "Janis" to explore recommendations

### Option A: Enhanced Jupyter Dashboard
**Simpler approach - good for portfolio:**
- Use `ipywidgets` for interactive controls
- Folium maps with district selection
- Display district "passport" when clicked

### Option B: Full Web App
**More impressive - requires web dev:**
- **Backend:** Flask/FastAPI (Python)
- **Frontend:** HTML/CSS/JavaScript + Leaflet.js
- **Features:**
  - Interactive map with layers (cafes, POIs, clusters)
  - Click district → show analytics panel
  - Recommendation engine: "Best districts for specialty coffee"

**Components:**
1. **Map Layers:**
   - Toggle: Show cafes (colored by rating)
   - Toggle: Show POIs (business centers, universities, etc.)
   - Toggle: Show cluster zones (colored by type)

2. **District "Passport":**
   ```
   📍 District: Teika
   🏷️  Type: Business Hub
   📊 Competition: 8/10 (28 cafes)
   🎯 Demand Potential: 9/10 (many offices)
   ⭐ Avg Competitor Rating: 4.30
   💡 Recommendation: "High competition but high demand. 
      Look for locations near VEF Kvartāls. Success possible 
      with high quality and unique offering."
   ```

3. **Recommendation Engine:**
   - Input: Desired cafe type (specialty, business, student)
   - Output: Top 3 recommended districts with reasoning

---

## 📚 LEARNING RESOURCES

### Concepts You'll Practice:
1. **Geospatial Analysis:** Working with coordinates, polygons, distances
2. **Feature Engineering:** Creating meaningful variables from raw data
3. **Clustering:** Unsupervised learning to find patterns
4. **Regression:** Supervised learning to predict outcomes
5. **Data Visualization:** Communicating insights effectively

### Recommended Order:
1. Start with EDA (understand your data first!)
2. Then feature engineering (create the variables you need)
3. Then clustering (find district types)
4. Then regression (predict success factors)
5. Finally, build product (bring it all together)

---

## 🎯 SUCCESS CRITERIA

### Minimum Viable Project (Portfolio-Ready):
- ✅ All raw data collected (DONE!)
- ✅ Feature engineering notebook with 10+ features
- ✅ EDA notebook with 5+ visualizations and insights
- ✅ K-Means clustering with 3-4 clusters and interpretation
- ✅ Regression model with R² > 0.5 and feature importance analysis
- ✅ Final recommendation: "Top 3 districts for specialty coffee shop"

### Stretch Goals (Impressive):
- Interactive web dashboard
- Time-series analysis (if you collect data over time)
- Competitor analysis (compare specific cafes)
- Price prediction model (if you collect price data)

---

## 📂 PROJECT STRUCTURE (CURRENT)

```
business-navigator/
├── 📊 DATA (Raw & Processed)
│   ├── riga_cafes_enriched_20251026_113656.csv (448 cafes)
│   ├── riga_pois_20251026_122518.csv (4,710 POIs)
│   ├── riga_districts.geojson (58 districts)
│   ├── cafes_with_districts_20251027_001410.csv (assigned)
│   └── district_statistics_20251027_001410.csv (aggregated)
│
├── 🗺️ MAPS (Visualizations)
│   ├── map_district_boundaries.html
│   ├── map_cafes_by_district.html
│   ├── map_cafe_density_heatmap.html
│   └── map_top_districts.html
│
├── 🛠️ SCRIPTS (Data Collection - DONE)
│   ├── collect_cafes.py (Google Places API)
│   ├── collect_pois.py (POI collection)
│   ├── get_districts.py (District boundaries)
│   ├── analyze_districts.py (Spatial join & stats)
│   └── create_district_maps.py (Visualization)
│
├── 📓 NOTEBOOKS (Your Work - TO DO)
│   ├── example_analysis.ipynb (starter template)
│   ├── 01_feature_engineering.ipynb (TO CREATE)
│   ├── 02_eda.ipynb (TO CREATE)
│   ├── 03_clustering.ipynb (TO CREATE)
│   └── 04_regression.ipynb (TO CREATE)
│
└── 📋 DOCS
    ├── README.md (project overview)
    ├── PROJECT_PLAN.md (this file)
    └── requirements.txt (dependencies)
```

---

## 🚀 NEXT STEPS

### Immediate (This Week):
1. **Review the data files** - open CSVs, understand structure
2. **Start EDA notebook** - load data, create basic visualizations
3. **Calculate first features** - cafe density, competition metrics

### Short-term (Next 2 Weeks):
1. **Complete feature engineering** - all proximity and competition features
2. **Build clustering model** - find district types
3. **Document insights** - what patterns do you see?

### Long-term (1 Month):
1. **Build regression model** - predict success factors
2. **Create final recommendation** - best districts for Janis
3. **Polish for portfolio** - clean notebooks, write conclusions

---

## 💡 TIPS FOR SUCCESS

1. **Start Simple:** Don't try to build everything at once. One notebook at a time.
2. **Document Everything:** Write markdown cells explaining your thinking
3. **Visualize Often:** A good chart is worth 1000 numbers
4. **Iterate:** First model won't be perfect - that's okay!
5. **Ask Questions:** I'm here to help you understand concepts, not do the work for you

---

## 🎓 KEY DATA SCIENCE CONCEPTS TO MASTER

1. **Spatial Join:** How to assign points (cafes) to polygons (districts)
2. **Distance Calculation:** Measuring proximity between locations
3. **Feature Scaling:** Why and how to normalize data for ML
4. **Clustering Interpretation:** Understanding what clusters mean
5. **Regression Interpretation:** Understanding coefficients and feature importance
6. **Cross-Validation:** Ensuring your model generalizes well
7. **Overfitting:** Recognizing when your model is too complex

---

Good luck! This is a fantastic project that combines real business value with solid data science skills. You have all the raw data you need - now it's time to extract insights! 🚀


