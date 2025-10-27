"""
Get Riga district boundaries from OpenStreetMap.
Saves as GeoJSON for easy use in analysis and mapping.
"""

import json
import requests
import geopandas as gpd
from shapely.geometry import shape
import pandas as pd


def get_riga_districts_osm():
    """
    Get Riga district boundaries from OpenStreetMap using Overpass API.
    """
    print("🗺️  Fetching Riga district boundaries from OpenStreetMap...")
    
    # Overpass API query for Riga districts
    # admin_level=9 is for city districts in Latvia
    overpass_url = "http://overpass-api.de/api/interpreter"
    
    overpass_query = """
    [out:json][timeout:60];
    area["name"="Rīga"]["admin_level"="6"]->.riga;
    (
      relation["admin_level"="9"](area.riga);
      relation["admin_level"="10"](area.riga);
    );
    out geom;
    """
    
    try:
        print("📡 Querying Overpass API...")
        response = requests.post(overpass_url, data={'data': overpass_query}, timeout=120)
        response.raise_for_status()
        
        data = response.json()
        elements = data.get('elements', [])
        
        print(f"✅ Found {len(elements)} administrative areas")
        
        if not elements:
            print("⚠️  No districts found with admin_level 9/10")
            return None
        
        # Convert to GeoDataFrame
        districts = []
        
        for element in elements:
            if element.get('type') != 'relation':
                continue
            
            tags = element.get('tags', {})
            name = tags.get('name', tags.get('name:en', 'Unknown'))
            
            # Skip if no name
            if name == 'Unknown':
                continue
            
            # Extract geometry
            members = element.get('members', [])
            
            # Try to build geometry from members
            # This is simplified - OSM relations can be complex
            coords = []
            for member in members:
                if member.get('type') == 'way' and member.get('role') == 'outer':
                    geometry = member.get('geometry', [])
                    coords.extend([(point['lon'], point['lat']) for point in geometry])
            
            if len(coords) < 3:
                continue
            
            # Create polygon
            try:
                from shapely.geometry import Polygon
                polygon = Polygon(coords)
                
                districts.append({
                    'name': name,
                    'name_lv': tags.get('name:lv', name),
                    'name_en': tags.get('name:en', name),
                    'admin_level': tags.get('admin_level'),
                    'osm_id': element.get('id'),
                    'geometry': polygon
                })
            except Exception as e:
                print(f"⚠️  Could not create polygon for {name}: {e}")
                continue
        
        if not districts:
            print("⚠️  Could not extract valid geometries")
            return None
        
        gdf = gpd.GeoDataFrame(districts, crs='EPSG:4326')
        print(f"✅ Successfully created GeoDataFrame with {len(gdf)} districts")
        
        return gdf
        
    except Exception as e:
        print(f"❌ Error fetching from OSM: {e}")
        return None


def get_riga_districts_nominatim():
    """
    Alternative method: Get Riga districts using Nominatim geocoding.
    Gets actual neighborhoods, not large administrative suburbs.
    """
    print("\n🗺️  Trying alternative method: Nominatim...")
    
    # Districts with alternative search terms for problematic ones
    district_search_terms = {
        "Čiekurkalns": ["Čiekurkalns, Riga", "Ciekurkalns, Riga", "Čiekurkalns mikrorajons, Riga"],
        "Zasulauks": ["Zasulauks, Riga", "Zasulauks mikrorajons, Riga"],
        "Rītabuļļi": ["Rītabuļļi, Riga", "Ritabulli, Riga", "Buļļi, Riga"],
        "Spilve": ["Spilve, Riga", "Spilve mikrorajons, Riga", "Spilves lidlauks, Riga"]
    }
    
    # Complete list of Riga neighborhoods (all 58 districts)
    riga_districts = [
        # Centra rajons (Central District)
        "Centrs", "Vecrīga",
        
        # Kurzemes rajons (Kurzeme District)
        "Āgenskalns", "Bolderāja", "Daugavgrīva", "Dzirciems", "Iļģuciems",
        "Imanta", "Kleisti", "Ķīpsala", "Rītabuļļi", "Spilve", "Voleri", "Zasulauks",
        
        # Ziemeļu rajons (Northern District)
        "Čiekurkalns", "Jaunciems", "Kundziņsala", "Mangaļsala", "Mežaparks",
        "Mīlgrāvis", "Pētersala-Andrejsala", "Sarkandaugava", "Trīsciems",
        "Vecāķi", "Vecdaugava", "Vecmīlgrāvis",
        
        # Latgales priekšpilsēta (Latgale Suburb)
        "Avoti", "Dārzciems", "Dārziņi", "Grīziņkalns", "Ķengarags",
        "Latgale", "Pļavnieki", "Rumbula", "Šķirotava",
        
        # Vidzemes priekšpilsēta (Vidzeme Suburb)
        "Berģi", "Brasa", "Brekši", "Bukulti", "Dreiliņi", "Jugla",
        "Mežciems", "Purvciems", "Skanste", "Suži", "Teika",
        
        # Zemgales priekšpilsēta (Zemgale Suburb)
        "Atgāzene", "Beberbeķi", "Bieriņi", "Bišumuiža", "Katlakalns",
        "Mūkupurvs", "Pleskodāle", "Salas", "Šampēteris", "Torņakalns",
        "Ziepniekkalns", "Zolitūde"
    ]
    
    districts = []
    
    for district in riga_districts:
        try:
            print(f"   Fetching: {district}...")
            
            # Get search terms (try alternatives for problematic districts)
            search_terms = district_search_terms.get(district, [f"{district}, Riga, Latvia"])
            if not isinstance(search_terms, list):
                search_terms = [f"{district}, Riga, Latvia"]
            
            found = False
            for search_term in search_terms:
                # Query Nominatim
                url = "https://nominatim.openstreetmap.org/search"
                params = {
                    'q': search_term,
                    'format': 'json',
                    'polygon_geojson': 1,
                    'limit': 3  # Get more results to find polygons
                }
                headers = {'User-Agent': 'RigaCafeAnalysis/1.0'}
                
                response = requests.get(url, params=params, headers=headers, timeout=10)
                response.raise_for_status()
                
                results = response.json()
                
                # Try to find a polygon result (not just a point)
                for result in results:
                    if result.get('geojson'):
                        geojson = result['geojson']
                        geom = shape(geojson)
                        
                        # Skip points, we want areas
                        if geom.geom_type != 'Point':
                            districts.append({
                                'name': district,
                                'display_name': result.get('display_name'),
                                'osm_type': result.get('osm_type'),
                                'osm_id': result.get('osm_id'),
                                'geometry': geom
                            })
                            print(f"      ✅ Found (using: {search_term})")
                            found = True
                            break
                
                if found:
                    break
                
                # Rate limiting between attempts
                time.sleep(0.5)
            
            if not found:
                print(f"      ⚠️  No area boundary found")
            
            # Rate limiting
            time.sleep(1)
            
        except Exception as e:
            print(f"      ❌ Error: {e}")
            continue
    
    if not districts:
        return None
    
    gdf = gpd.GeoDataFrame(districts, crs='EPSG:4326')
    print(f"\n✅ Created GeoDataFrame with {len(gdf)} districts")
    
    return gdf


def create_simple_grid():
    """
    Fallback: Create a simple grid over Riga if we can't get real boundaries.
    """
    print("\n🗺️  Creating simple grid as fallback...")
    
    from shapely.geometry import box
    
    # Riga approximate bounds
    min_lat, max_lat = 56.85, 57.05
    min_lon, max_lon = 23.95, 24.25
    
    # Create 5x5 grid
    lat_step = (max_lat - min_lat) / 5
    lon_step = (max_lon - min_lon) / 5
    
    grid_cells = []
    
    for i in range(5):
        for j in range(5):
            cell_min_lat = min_lat + i * lat_step
            cell_max_lat = min_lat + (i + 1) * lat_step
            cell_min_lon = min_lon + j * lon_step
            cell_max_lon = min_lon + (j + 1) * lon_step
            
            polygon = box(cell_min_lon, cell_min_lat, cell_max_lon, cell_max_lat)
            
            grid_cells.append({
                'name': f'Grid_{i}_{j}',
                'grid_row': i,
                'grid_col': j,
                'geometry': polygon
            })
    
    gdf = gpd.GeoDataFrame(grid_cells, crs='EPSG:4326')
    print(f"✅ Created {len(gdf)} grid cells")
    
    return gdf


def save_districts(gdf, filename='riga_districts.geojson'):
    """Save districts to GeoJSON file."""
    if gdf is None or len(gdf) == 0:
        print("❌ No data to save")
        return False
    
    gdf.to_file(filename, driver='GeoJSON')
    print(f"\n💾 Saved to: {filename}")
    print(f"📊 Districts: {len(gdf)}")
    print(f"\n📋 District names:")
    for name in sorted(gdf['name'].tolist()):
        print(f"   - {name}")
    
    return True


def main():
    """Main execution."""
    print("=" * 70)
    print("🗺️  RIGA DISTRICT BOUNDARIES COLLECTOR")
    print("=" * 70)
    print()
    
    # Check if geopandas is installed
    try:
        import geopandas
        import shapely
    except ImportError:
        print("❌ Required libraries not installed!")
        print("\nInstall with:")
        print("  pip install geopandas shapely")
        return
    
    gdf = None
    
    # Method 1: Try Overpass API
    print("Method 1: OpenStreetMap Overpass API")
    print("-" * 70)
    gdf = get_riga_districts_osm()
    
    # Method 2: Try Nominatim if Overpass failed
    if gdf is None or len(gdf) == 0:
        print("\nMethod 2: Nominatim Geocoding")
        print("-" * 70)
        gdf = get_riga_districts_nominatim()
    
    # Method 3: Create simple grid as fallback
    if gdf is None or len(gdf) == 0:
        print("\nMethod 3: Simple Grid (Fallback)")
        print("-" * 70)
        gdf = create_simple_grid()
    
    # Save results
    if gdf is not None and len(gdf) > 0:
        save_districts(gdf)
        
        print("\n" + "=" * 70)
        print("✅ SUCCESS!")
        print("=" * 70)
        print("\n💡 Next steps:")
        print("   1. Use this GeoJSON to assign districts to cafes")
        print("   2. Calculate district-level statistics")
        print("   3. Visualize cafe density by district")
    else:
        print("\n❌ Could not retrieve district boundaries")
        print("\n💡 Alternative: You can manually create districts or use grid cells")


if __name__ == "__main__":
    main()

