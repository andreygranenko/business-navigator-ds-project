"""
District-level analysis of Riga cafes.
Assigns districts to cafes and calculates statistics by district.
"""

import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
import json
import os
import glob


def load_data():
    """Load all necessary data files."""
    print("📁 Loading data files...")
    
    # Load cafes
    cafe_files = glob.glob('riga_cafes_enriched_*.csv')
    if not cafe_files:
        raise FileNotFoundError("No cafe data found! Run collect_cafes.py first.")
    cafe_file = sorted(cafe_files)[-1]
    print(f"   Cafes: {cafe_file}")
    cafes_df = pd.read_csv(cafe_file)
    
    # Load districts
    if not os.path.exists('riga_districts.geojson'):
        raise FileNotFoundError("No district data found! Run get_districts.py first.")
    print(f"   Districts: riga_districts.geojson")
    districts_gdf = gpd.read_file('riga_districts.geojson')
    
    # Load POIs (optional)
    poi_files = glob.glob('riga_pois_*.csv')
    pois_df = None
    if poi_files:
        poi_file = sorted(poi_files)[-1]
        print(f"   POIs: {poi_file}")
        pois_df = pd.read_csv(poi_file)
    
    print(f"\n✅ Loaded:")
    print(f"   {len(cafes_df)} cafes")
    print(f"   {len(districts_gdf)} districts")
    if pois_df is not None:
        print(f"   {len(pois_df)} POIs")
    
    return cafes_df, districts_gdf, pois_df


def assign_districts_to_cafes(cafes_df, districts_gdf):
    """Assign district to each cafe based on location."""
    print("\n🗺️  Assigning districts to cafes...")
    
    # Create GeoDataFrame from cafes
    cafes_gdf = gpd.GeoDataFrame(
        cafes_df,
        geometry=[Point(xy) for xy in zip(cafes_df.longitude, cafes_df.latitude)],
        crs='EPSG:4326'
    )
    
    # Spatial join to assign districts
    cafes_with_districts = gpd.sjoin(
        cafes_gdf, 
        districts_gdf[['name', 'geometry']], 
        how='left', 
        predicate='within'
    )
    
    # Rename district column (handle both 'name_right' and 'name' from spatial join)
    if 'name_right' in cafes_with_districts.columns:
        cafes_with_districts = cafes_with_districts.rename(columns={'name_right': 'district'})
    elif 'name' in cafes_with_districts.columns:
        cafes_with_districts = cafes_with_districts.rename(columns={'name': 'district'})
    
    # Drop unnecessary columns from join
    cols_to_drop = ['index_right', 'geometry']
    cafes_with_districts = cafes_with_districts.drop(columns=[c for c in cols_to_drop if c in cafes_with_districts.columns])
    
    # Convert back to regular DataFrame
    cafes_with_districts = pd.DataFrame(cafes_with_districts)
    
    # Count assignments
    assigned = cafes_with_districts['district'].notna().sum()
    unassigned = cafes_with_districts['district'].isna().sum()
    
    print(f"   ✅ Assigned: {assigned} cafes")
    print(f"   ⚠️  Unassigned: {unassigned} cafes (outside district boundaries)")
    
    return cafes_with_districts


def calculate_district_statistics(cafes_df):
    """Calculate comprehensive statistics for each district."""
    print("\n📊 Calculating district statistics...")
    
    # Filter out cafes without district assignment
    cafes_with_district = cafes_df[cafes_df['district'].notna()].copy()
    
    # Group by district
    district_stats = []
    
    for district in sorted(cafes_with_district['district'].unique()):
        district_cafes = cafes_with_district[cafes_with_district['district'] == district]
        
        stats = {
            'district': district,
            'total_cafes': len(district_cafes),
            'operational_cafes': len(district_cafes[district_cafes['business_status'] == 'OPERATIONAL']),
            
            # Rating statistics
            'avg_rating': district_cafes['rating'].mean(),
            'median_rating': district_cafes['rating'].median(),
            'cafes_with_ratings': district_cafes['rating'].notna().sum(),
            
            # Popularity
            'total_reviews': district_cafes['user_ratings_total'].sum(),
            'avg_reviews_per_cafe': district_cafes['user_ratings_total'].mean(),
            
            # Quality tiers
            'excellent_cafes': len(district_cafes[district_cafes['rating'] >= 4.5]),  # 4.5+
            'good_cafes': len(district_cafes[(district_cafes['rating'] >= 4.0) & (district_cafes['rating'] < 4.5)]),
            'average_cafes': len(district_cafes[(district_cafes['rating'] >= 3.5) & (district_cafes['rating'] < 4.0)]),
            'below_average_cafes': len(district_cafes[district_cafes['rating'] < 3.5]),
            
            # Business info
            'cafes_with_website': district_cafes['website'].notna().sum(),
            'cafes_with_phone': district_cafes['formatted_phone_number'].notna().sum(),
            
            # Price level
            'avg_price_level': district_cafes['price_level'].mean(),
            
            # Competition metrics
            'cafe_density_score': len(district_cafes),  # Simple count for now
        }
        
        district_stats.append(stats)
    
    stats_df = pd.DataFrame(district_stats)
    
    # Calculate percentages
    stats_df['pct_with_ratings'] = (stats_df['cafes_with_ratings'] / stats_df['total_cafes'] * 100).round(1)
    stats_df['pct_excellent'] = (stats_df['excellent_cafes'] / stats_df['total_cafes'] * 100).round(1)
    stats_df['pct_with_website'] = (stats_df['cafes_with_website'] / stats_df['total_cafes'] * 100).round(1)
    
    # Sort by total cafes
    stats_df = stats_df.sort_values('total_cafes', ascending=False)
    
    print(f"   ✅ Calculated statistics for {len(stats_df)} districts")
    
    return stats_df


def print_district_report(stats_df, cafes_df):
    """Print comprehensive district analysis report."""
    print("\n" + "=" * 80)
    print("📊 RIGA CAFE ANALYSIS BY DISTRICT")
    print("=" * 80)
    
    print(f"\n📍 Total Districts Analyzed: {len(stats_df)}")
    print(f"📍 Total Cafes: {cafes_df['district'].notna().sum()}")
    
    # Top 5 districts by cafe count
    print("\n" + "=" * 80)
    print("🏆 TOP 5 DISTRICTS BY CAFE COUNT")
    print("=" * 80)
    
    for idx, row in stats_df.head(5).iterrows():
        print(f"\n{idx+1}. {row['district']}")
        print(f"   📊 Total Cafes: {int(row['total_cafes'])}")
        print(f"   ⭐ Avg Rating: {row['avg_rating']:.2f}")
        print(f"   💬 Total Reviews: {int(row['total_reviews']):,}")
        print(f"   🌟 Excellent (4.5+): {int(row['excellent_cafes'])} ({row['pct_excellent']:.1f}%)")
        print(f"   🌐 With Website: {int(row['cafes_with_website'])} ({row['pct_with_website']:.1f}%)")
    
    # Top 5 districts by average rating
    print("\n" + "=" * 80)
    print("⭐ TOP 5 DISTRICTS BY AVERAGE RATING")
    print("=" * 80)
    
    top_rated = stats_df[stats_df['cafes_with_ratings'] >= 5].nlargest(5, 'avg_rating')
    
    for idx, (_, row) in enumerate(top_rated.iterrows(), 1):
        print(f"\n{idx}. {row['district']}")
        print(f"   ⭐ Avg Rating: {row['avg_rating']:.2f}")
        print(f"   📊 Total Cafes: {int(row['total_cafes'])}")
        print(f"   🌟 Excellent (4.5+): {int(row['excellent_cafes'])}")
    
    # Competition analysis
    print("\n" + "=" * 80)
    print("🔥 COMPETITION ANALYSIS")
    print("=" * 80)
    
    print(f"\n🏙️  High Competition Districts (10+ cafes):")
    high_comp = stats_df[stats_df['total_cafes'] >= 10]
    for _, row in high_comp.iterrows():
        print(f"   {row['district']}: {int(row['total_cafes'])} cafes (Avg rating: {row['avg_rating']:.2f})")
    
    print(f"\n🌱 Low Competition Districts (<10 cafes):")
    low_comp = stats_df[stats_df['total_cafes'] < 10]
    for _, row in low_comp.iterrows():
        print(f"   {row['district']}: {int(row['total_cafes'])} cafes (Avg rating: {row['avg_rating']:.2f})")
    
    # Quality analysis
    print("\n" + "=" * 80)
    print("💎 QUALITY ANALYSIS")
    print("=" * 80)
    
    print(f"\n🌟 Districts with Highest % of Excellent Cafes (4.5+):")
    quality_districts = stats_df[stats_df['total_cafes'] >= 5].nlargest(5, 'pct_excellent')
    for _, row in quality_districts.iterrows():
        print(f"   {row['district']}: {row['pct_excellent']:.1f}% excellent ({int(row['excellent_cafes'])}/{int(row['total_cafes'])})")
    
    print("\n" + "=" * 80)


def save_results(cafes_with_districts, stats_df):
    """Save analysis results."""
    print("\n💾 Saving results...")
    
    from datetime import datetime
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    # Save cafes with district assignments
    cafes_file = f'cafes_with_districts_{timestamp}.csv'
    cafes_with_districts.to_csv(cafes_file, index=False, encoding='utf-8-sig')
    print(f"   ✅ Cafes with districts: {cafes_file}")
    
    # Save district statistics
    stats_file = f'district_statistics_{timestamp}.csv'
    stats_df.to_csv(stats_file, index=False, encoding='utf-8-sig')
    print(f"   ✅ District statistics: {stats_file}")
    
    return cafes_file, stats_file


def main():
    """Main execution."""
    print("=" * 80)
    print("🗺️  RIGA DISTRICT ANALYSIS")
    print("=" * 80)
    print()
    
    try:
        # Load data
        cafes_df, districts_gdf, pois_df = load_data()
        
        # Assign districts
        cafes_with_districts = assign_districts_to_cafes(cafes_df, districts_gdf)
        
        # Calculate statistics
        stats_df = calculate_district_statistics(cafes_with_districts)
        
        # Print report
        print_district_report(stats_df, cafes_with_districts)
        
        # Save results
        cafes_file, stats_file = save_results(cafes_with_districts, stats_df)
        
        print("\n" + "=" * 80)
        print("✅ ANALYSIS COMPLETE!")
        print("=" * 80)
        print(f"\n📁 Files created:")
        print(f"   - {cafes_file}")
        print(f"   - {stats_file}")
        
        print("\n💡 Next steps:")
        print("   1. Create district maps: python create_district_maps.py")
        print("   2. Visualize cafe density by district")
        print("   3. Start ML modeling with district features")
        
    except FileNotFoundError as e:
        print(f"\n❌ Error: {e}")
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

