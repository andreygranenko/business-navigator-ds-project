"""
Create interactive maps showing cafe distribution by districts.
Includes district boundaries, cafe locations, and density visualization.
"""

import pandas as pd
import geopandas as gpd
import glob
import os

try:
    import folium
    from folium.plugins import HeatMap, MarkerCluster
    import branca.colormap as cm
except ImportError:
    print("❌ Error: folium not installed!")
    print("\nInstall it with:")
    print("  pip install folium")
    exit(1)


def load_data():
    """Load all necessary data."""
    print("📁 Loading data...")
    
    # Load cafes with districts
    cafe_files = glob.glob('cafes_with_districts_*.csv')
    if not cafe_files:
        raise FileNotFoundError("No cafe data with districts! Run analyze_districts.py first.")
    cafe_file = sorted(cafe_files)[-1]
    print(f"   Cafes: {cafe_file}")
    cafes_df = pd.read_csv(cafe_file)
    
    # Load districts
    if not os.path.exists('riga_districts.geojson'):
        raise FileNotFoundError("No district boundaries! Run get_districts.py first.")
    print(f"   Districts: riga_districts.geojson")
    districts_gdf = gpd.read_file('riga_districts.geojson')
    
    # Load district statistics
    stats_files = glob.glob('district_statistics_*.csv')
    if stats_files:
        stats_file = sorted(stats_files)[-1]
        print(f"   Statistics: {stats_file}")
        stats_df = pd.read_csv(stats_file)
    else:
        stats_df = None
    
    print(f"\n✅ Loaded {len(cafes_df)} cafes, {len(districts_gdf)} districts")
    
    return cafes_df, districts_gdf, stats_df


def create_district_boundaries_map(cafes_df, districts_gdf, stats_df):
    """Create map with district boundaries and cafe counts."""
    print("\n🗺️  Creating district boundaries map...")
    
    # Riga center
    riga_center = [56.9496, 24.1052]
    
    # Create map
    m = folium.Map(
        location=riga_center,
        zoom_start=11,
        tiles='OpenStreetMap'
    )
    
    # Add tile layers
    folium.TileLayer('cartodbpositron', name='Light Map').add_to(m)
    
    # Merge statistics with districts
    if stats_df is not None:
        districts_with_stats = districts_gdf.merge(
            stats_df[['district', 'total_cafes', 'avg_rating']], 
            left_on='name', 
            right_on='district',
            how='left'
        )
    else:
        districts_with_stats = districts_gdf.copy()
        districts_with_stats['total_cafes'] = 0
        districts_with_stats['avg_rating'] = 0
    
    # Fill NaN values
    districts_with_stats['total_cafes'] = districts_with_stats['total_cafes'].fillna(0)
    districts_with_stats['avg_rating'] = districts_with_stats['avg_rating'].fillna(0)
    
    # Create colormap based on cafe count
    max_cafes = districts_with_stats['total_cafes'].max()
    colormap = cm.LinearColormap(
        colors=['#ffffcc', '#ffeda0', '#fed976', '#feb24c', '#fd8d3c', '#fc4e2a', '#e31a1c', '#bd0026'],
        vmin=0,
        vmax=max_cafes,
        caption='Number of Cafes'
    )
    
    # Add district polygons
    for idx, row in districts_with_stats.iterrows():
        # Get color based on cafe count
        cafe_count = row['total_cafes']
        color = colormap(cafe_count) if cafe_count > 0 else '#cccccc'
        
        # Create popup
        popup_html = f"""
        <div style="font-family: Arial; width: 250px;">
            <h3 style="margin: 0 0 10px 0; color: #2c3e50;">{row['name']}</h3>
            <hr style="margin: 5px 0;">
            <p style="margin: 5px 0;">
                <b>📊 Total Cafes:</b> {int(cafe_count)}<br>
                <b>⭐ Avg Rating:</b> {row['avg_rating']:.2f}<br>
            </p>
        </div>
        """
        
        # Add polygon
        folium.GeoJson(
            row['geometry'],
            style_function=lambda x, color=color: {
                'fillColor': color,
                'color': 'black',
                'weight': 2,
                'fillOpacity': 0.5
            },
            popup=folium.Popup(popup_html, max_width=300),
            tooltip=f"{row['name']}: {int(cafe_count)} cafes"
        ).add_to(m)
    
    # Add colormap to map
    colormap.add_to(m)
    
    # Add layer control
    folium.LayerControl().add_to(m)
    
    # Add legend
    legend_html = """
    <div style="position: fixed; 
                bottom: 50px; right: 50px; width: 200px; height: auto; 
                background-color: white; border:2px solid grey; z-index:9999; 
                font-size:14px; padding: 10px; border-radius: 5px;
                box-shadow: 2px 2px 6px rgba(0,0,0,0.3);">
        <h4 style="margin-top: 0;">District Legend</h4>
        <p style="margin: 5px 0;"><span style="color: #bd0026;">●</span> High density (50+ cafes)</p>
        <p style="margin: 5px 0;"><span style="color: #fc4e2a;">●</span> Medium-high (30-50)</p>
        <p style="margin: 5px 0;"><span style="color: #feb24c;">●</span> Medium (15-30)</p>
        <p style="margin: 5px 0;"><span style="color: #fed976;">●</span> Low (5-15)</p>
        <p style="margin: 5px 0;"><span style="color: #ffffcc;">●</span> Very low (<5)</p>
        <p style="margin: 5px 0;"><span style="color: #cccccc;">●</span> No data</p>
    </div>
    """
    m.get_root().html.add_child(folium.Element(legend_html))
    
    # Save
    output_file = 'map_district_boundaries.html'
    m.save(output_file)
    print(f"   ✅ Saved to: {output_file}")
    
    return output_file


def create_cafes_by_district_map(cafes_df, districts_gdf):
    """Create map with cafes color-coded by district."""
    print("\n🗺️  Creating cafes by district map...")
    
    # Riga center
    riga_center = [56.9496, 24.1052]
    
    # Create map
    m = folium.Map(
        location=riga_center,
        zoom_start=11,
        tiles='OpenStreetMap'
    )
    
    folium.TileLayer('cartodbpositron', name='Light Map').add_to(m)
    
    # Add district boundaries (light)
    folium.GeoJson(
        districts_gdf,
        style_function=lambda x: {
            'fillColor': 'transparent',
            'color': 'gray',
            'weight': 2,
            'fillOpacity': 0
        },
        name='District Boundaries'
    ).add_to(m)
    
    # Get unique districts
    districts = cafes_df['district'].dropna().unique()
    
    # Color palette for districts
    colors = ['red', 'blue', 'green', 'purple', 'orange', 'darkred', 
              'lightred', 'beige', 'darkblue', 'darkgreen', 'cadetblue', 
              'darkpurple', 'white', 'pink', 'lightblue', 'lightgreen', 
              'gray', 'black', 'lightgray']
    
    district_colors = {district: colors[i % len(colors)] for i, district in enumerate(sorted(districts))}
    
    # Create feature groups for each district
    district_groups = {}
    for district in sorted(districts):
        district_groups[district] = folium.FeatureGroup(name=f"{district}", show=True)
    
    # Add unassigned group
    unassigned_group = folium.FeatureGroup(name="Unassigned (Outside Districts)", show=True)
    
    # Add cafes
    for idx, row in cafes_df.iterrows():
        if pd.notna(row['latitude']) and pd.notna(row['longitude']):
            district = row['district']
            
            # Determine color and group
            if pd.notna(district):
                color = district_colors.get(district, 'gray')
                group = district_groups.get(district, unassigned_group)
            else:
                color = 'gray'
                group = unassigned_group
            
            # Create popup
            cafe_name = row.get('name', 'Unknown Cafe')
            popup_html = f"""
            <div style="font-family: Arial; width: 250px;">
                <h4 style="margin: 0 0 10px 0;">{cafe_name}</h4>
                <hr style="margin: 5px 0;">
                <p style="margin: 5px 0; font-size: 12px;">
                    <b>🏘️ District:</b> {district if pd.notna(district) else 'Unassigned'}<br>
                    <b>⭐ Rating:</b> {row['rating'] if pd.notna(row['rating']) else 'N/A'}<br>
                    <b>💬 Reviews:</b> {int(row['user_ratings_total']) if pd.notna(row['user_ratings_total']) else 'N/A'}<br>
                    <b>📍 Address:</b> {row['vicinity'] if pd.notna(row['vicinity']) else 'N/A'}
                </p>
            </div>
            """
            
            folium.CircleMarker(
                location=[row['latitude'], row['longitude']],
                radius=6,
                popup=folium.Popup(popup_html, max_width=300),
                tooltip=cafe_name,
                color=color,
                fill=True,
                fillColor=color,
                fillOpacity=0.7,
                weight=2
            ).add_to(group)
    
    # Add all groups to map
    for group in district_groups.values():
        group.add_to(m)
    unassigned_group.add_to(m)
    
    # Add layer control
    folium.LayerControl(collapsed=False).add_to(m)
    
    # Add statistics
    stats_html = f"""
    <div style="position: fixed; 
                top: 10px; right: 10px; width: 250px; height: auto; 
                background-color: white; border:2px solid grey; z-index:9999; 
                font-size:13px; padding: 15px; border-radius: 5px;
                box-shadow: 2px 2px 6px rgba(0,0,0,0.3);">
        <h3 style="margin-top: 0;">📊 Cafe Distribution</h3>
        <hr style="margin: 10px 0;">
        <p style="margin: 5px 0;"><b>Total Cafes:</b> {len(cafes_df)}</p>
        <p style="margin: 5px 0;"><b>Districts:</b> {len(districts)}</p>
        <p style="margin: 5px 0;"><b>Assigned:</b> {cafes_df['district'].notna().sum()}</p>
        <p style="margin: 5px 0;"><b>Unassigned:</b> {cafes_df['district'].isna().sum()}</p>
        <hr style="margin: 10px 0;">
        <p style="margin: 5px 0; font-size: 11px; color: #7f8c8d;">
            💡 Toggle districts using layer control<br>
            🖱️ Click markers for cafe details
        </p>
    </div>
    """
    m.get_root().html.add_child(folium.Element(stats_html))
    
    # Save
    output_file = 'map_cafes_by_district.html'
    m.save(output_file)
    print(f"   ✅ Saved to: {output_file}")
    
    return output_file


def create_density_heatmap(cafes_df, districts_gdf):
    """Create heat map showing cafe density."""
    print("\n🗺️  Creating cafe density heat map...")
    
    # Riga center
    riga_center = [56.9496, 24.1052]
    
    # Create map
    m = folium.Map(
        location=riga_center,
        zoom_start=11,
        tiles='OpenStreetMap'
    )
    
    folium.TileLayer('cartodbpositron', name='Light Map').add_to(m)
    
    # Add district boundaries
    folium.GeoJson(
        districts_gdf,
        style_function=lambda x: {
            'fillColor': 'transparent',
            'color': 'black',
            'weight': 2,
            'fillOpacity': 0
        },
        name='District Boundaries'
    ).add_to(m)
    
    # Prepare heat map data
    heat_data = []
    for idx, row in cafes_df.iterrows():
        if pd.notna(row['latitude']) and pd.notna(row['longitude']):
            # Weight by rating if available
            weight = row['rating'] if pd.notna(row['rating']) else 3.0
            heat_data.append([row['latitude'], row['longitude'], weight])
    
    # Add heat map
    HeatMap(
        heat_data,
        radius=15,
        blur=25,
        max_zoom=13,
        name='Cafe Density'
    ).add_to(m)
    
    # Add layer control
    folium.LayerControl().add_to(m)
    
    # Add info box
    info_html = """
    <div style="position: fixed; 
                top: 10px; right: 10px; width: 250px; height: auto; 
                background-color: white; border:2px solid grey; z-index:9999; 
                font-size:13px; padding: 15px; border-radius: 5px;
                box-shadow: 2px 2px 6px rgba(0,0,0,0.3);">
        <h3 style="margin-top: 0;">🔥 Cafe Density</h3>
        <hr style="margin: 10px 0;">
        <p style="margin: 5px 0;">
            <span style="color: red;">●</span> High density (hot spots)<br>
            <span style="color: yellow;">●</span> Medium density<br>
            <span style="color: blue;">●</span> Low density
        </p>
        <hr style="margin: 10px 0;">
        <p style="margin: 5px 0; font-size: 11px; color: #7f8c8d;">
            💡 Red areas = high competition<br>
            💡 Blue areas = opportunities
        </p>
    </div>
    """
    m.get_root().html.add_child(folium.Element(info_html))
    
    # Save
    output_file = 'map_cafe_density_heatmap.html'
    m.save(output_file)
    print(f"   ✅ Saved to: {output_file}")
    
    return output_file


def create_top_districts_comparison(cafes_df, districts_gdf, stats_df):
    """Create map highlighting top districts by different metrics."""
    print("\n🗺️  Creating top districts comparison map...")
    
    if stats_df is None:
        print("   ⚠️  No statistics available, skipping...")
        return None
    
    # Riga center
    riga_center = [56.9496, 24.1052]
    
    # Create map
    m = folium.Map(
        location=riga_center,
        zoom_start=11,
        tiles='OpenStreetMap'
    )
    
    folium.TileLayer('cartodbpositron', name='Light Map').add_to(m)
    
    # Get top districts by different metrics
    top_by_count = set(stats_df.nlargest(5, 'total_cafes')['district'])
    top_by_rating = set(stats_df[stats_df['cafes_with_ratings'] >= 5].nlargest(5, 'avg_rating')['district'])
    top_by_quality = set(stats_df[stats_df['total_cafes'] >= 5].nlargest(5, 'pct_excellent')['district'])
    
    # Merge with districts
    districts_with_stats = districts_gdf.merge(
        stats_df[['district', 'total_cafes', 'avg_rating', 'pct_excellent']], 
        left_on='name', 
        right_on='district',
        how='left'
    )
    
    # Add district polygons with highlighting
    for idx, row in districts_with_stats.iterrows():
        district_name = row['name']
        
        # Determine color based on category
        if district_name in top_by_count:
            color = '#e31a1c'  # Red - high competition
            category = "High Competition"
        elif district_name in top_by_rating:
            color = '#33a02c'  # Green - high quality
            category = "High Quality"
        elif district_name in top_by_quality:
            color = '#1f78b4'  # Blue - excellent cafes
            category = "Most Excellent Cafes"
        else:
            color = '#cccccc'  # Gray - other
            category = "Other"
        
        # Create popup
        total_cafes = int(row['total_cafes']) if pd.notna(row['total_cafes']) else 0
        avg_rating = f"{row['avg_rating']:.2f}" if pd.notna(row['avg_rating']) else 'N/A'
        pct_excellent = f"{row['pct_excellent']:.1f}" if pd.notna(row['pct_excellent']) else '0'
        
        popup_html = f"""
        <div style="font-family: Arial; width: 250px;">
            <h3 style="margin: 0 0 10px 0; color: #2c3e50;">{district_name}</h3>
            <hr style="margin: 5px 0;">
            <p style="margin: 5px 0;">
                <b>Category:</b> {category}<br>
                <b>📊 Cafes:</b> {total_cafes}<br>
                <b>⭐ Avg Rating:</b> {avg_rating}<br>
                <b>🌟 % Excellent:</b> {pct_excellent}%
            </p>
        </div>
        """
        
        # Add polygon
        folium.GeoJson(
            row['geometry'],
            style_function=lambda x, color=color: {
                'fillColor': color,
                'color': 'black',
                'weight': 2,
                'fillOpacity': 0.6
            },
            popup=folium.Popup(popup_html, max_width=300),
            tooltip=f"{district_name} - {category}"
        ).add_to(m)
    
    # Add legend
    legend_html = """
    <div style="position: fixed; 
                bottom: 50px; right: 50px; width: 220px; height: auto; 
                background-color: white; border:2px solid grey; z-index:9999; 
                font-size:14px; padding: 10px; border-radius: 5px;
                box-shadow: 2px 2px 6px rgba(0,0,0,0.3);">
        <h4 style="margin-top: 0;">District Categories</h4>
        <p style="margin: 5px 0;"><span style="color: #e31a1c;">●</span> High Competition (Top 5 by count)</p>
        <p style="margin: 5px 0;"><span style="color: #33a02c;">●</span> High Quality (Top 5 by rating)</p>
        <p style="margin: 5px 0;"><span style="color: #1f78b4;">●</span> Most Excellent (Top 5 by % 4.5+)</p>
        <p style="margin: 5px 0;"><span style="color: #cccccc;">●</span> Other districts</p>
    </div>
    """
    m.get_root().html.add_child(folium.Element(legend_html))
    
    # Save
    output_file = 'map_top_districts.html'
    m.save(output_file)
    print(f"   ✅ Saved to: {output_file}")
    
    return output_file


def main():
    """Main execution."""
    print("=" * 80)
    print("🗺️  DISTRICT MAP GENERATOR")
    print("=" * 80)
    print()
    
    try:
        # Load data
        cafes_df, districts_gdf, stats_df = load_data()
        
        # Create maps
        files_created = []
        
        # 1. District boundaries with cafe counts
        file1 = create_district_boundaries_map(cafes_df, districts_gdf, stats_df)
        files_created.append(file1)
        
        # 2. Cafes colored by district
        file2 = create_cafes_by_district_map(cafes_df, districts_gdf)
        files_created.append(file2)
        
        # 3. Density heat map
        file3 = create_density_heatmap(cafes_df, districts_gdf)
        files_created.append(file3)
        
        # 4. Top districts comparison
        file4 = create_top_districts_comparison(cafes_df, districts_gdf, stats_df)
        if file4:
            files_created.append(file4)
        
        # Summary
        print("\n" + "=" * 80)
        print("✅ ALL MAPS CREATED!")
        print("=" * 80)
        print(f"\n📁 Files created:")
        for file in files_created:
            print(f"   - {file}")
        
        print("\n🌐 Open any HTML file in your browser to explore!")
        print("\n💡 Map descriptions:")
        print("   1. District Boundaries - Shows cafe density by color")
        print("   2. Cafes by District - Each district has different color")
        print("   3. Density Heat Map - Red = high competition, Blue = opportunity")
        print("   4. Top Districts - Highlights best districts by metrics")
        
    except FileNotFoundError as e:
        print(f"\n❌ Error: {e}")
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

