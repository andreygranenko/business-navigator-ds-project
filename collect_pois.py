"""
Collect Points of Interest (POIs) in Riga - traffic generators.
Includes: business centers, universities, tourist attractions, parks, transport hubs.
"""

import os
import time
import pandas as pd
from datetime import datetime
from typing import List, Dict, Any
from dotenv import load_dotenv
import googlemaps
from tqdm import tqdm

load_dotenv()


class RigaPOICollector:
    """Collector for Points of Interest in Riga."""
    
    # Define POI categories and their Google Places types
    POI_CATEGORIES = {
        'business_centers': {
            'types': ['office_building'],
            'description': 'Business centers and office buildings'
        },
        'universities': {
            'types': ['university'],
            'description': 'Universities and colleges'
        },
        'tourist_attractions': {
            'types': ['tourist_attraction', 'museum', 'art_gallery', 'church'],
            'description': 'Tourist attractions, museums, churches'
        },
        'parks': {
            'types': ['park'],
            'description': 'Parks and green spaces'
        },
        'transport_hubs': {
            'types': ['bus_station', 'train_station', 'transit_station', 'subway_station'],
            'description': 'Major transport hubs and stations'
        }
    }
    
    def __init__(self):
        """Initialize the collector."""
        self.api_key = os.getenv('GOOGLE_PLACES_API_KEY')
        if not self.api_key:
            raise ValueError("GOOGLE_PLACES_API_KEY not found in environment variables")
        
        self.gmaps = googlemaps.Client(key=self.api_key)
        
        # Riga coordinates
        self.riga_center = {
            'lat': float(os.getenv('RIGA_CENTER_LAT', 56.9496)),
            'lng': float(os.getenv('RIGA_CENTER_LNG', 24.1052))
        }
        
        self.all_pois = []
        
    def search_pois_by_type(self, poi_type: str, location: Dict[str, float], radius: int = 10000) -> List[Dict]:
        """
        Search for POIs of a specific type.
        
        Args:
            poi_type: Google Places type (e.g., 'university', 'park')
            location: Dictionary with 'lat' and 'lng'
            radius: Search radius in meters
            
        Returns:
            List of POI dictionaries
        """
        pois = []
        
        try:
            places_result = self.gmaps.places_nearby(
                location=(location['lat'], location['lng']),
                radius=radius,
                type=poi_type
            )
            
            pois.extend(places_result.get('results', []))
            
            # Handle pagination
            while 'next_page_token' in places_result:
                time.sleep(2)  # Required delay
                places_result = self.gmaps.places_nearby(
                    page_token=places_result['next_page_token']
                )
                pois.extend(places_result.get('results', []))
                
        except Exception as e:
            print(f"\n⚠️  Error searching {poi_type}: {e}")
            
        return pois
    
    def get_place_details(self, place_id: str) -> Dict[str, Any]:
        """Get detailed information for a place."""
        try:
            place_details = self.gmaps.place(
                place_id=place_id,
                fields=[
                    'place_id', 'name', 'formatted_address', 'geometry',
                    'rating', 'user_ratings_total', 'type',
                    'website', 'formatted_phone_number', 'international_phone_number',
                    'url', 'vicinity', 'business_status', 'plus_code',
                    'opening_hours', 'wheelchair_accessible_entrance',
                    'editorial_summary', 'icon'
                ]
            )
            
            time.sleep(0.05)  # Rate limiting
            return place_details.get('result', {})
            
        except Exception as e:
            print(f"\n⚠️  Error getting details for {place_id}: {e}")
            return {}
    
    def extract_poi_data(self, place_basic: Dict, place_details: Dict, category: str) -> Dict[str, Any]:
        """Extract and structure POI data."""
        data = {**place_basic, **place_details}
        
        poi_data = {
            # Identification
            'place_id': data.get('place_id'),
            'name': data.get('name'),
            'category': category,  # Our category (business_centers, universities, etc.)
            'google_types': ','.join(data.get('types', [])) if data.get('types') else ','.join(data.get('type', [])),
            'business_status': data.get('business_status'),
            
            # Location
            'formatted_address': data.get('formatted_address'),
            'vicinity': data.get('vicinity'),
            'latitude': data.get('geometry', {}).get('location', {}).get('lat'),
            'longitude': data.get('geometry', {}).get('location', {}).get('lng'),
            'plus_code_global': data.get('plus_code', {}).get('global_code') if data.get('plus_code') else None,
            'plus_code_compound': data.get('plus_code', {}).get('compound_code') if data.get('plus_code') else None,
            
            # Popularity & Rating
            'rating': data.get('rating'),
            'user_ratings_total': data.get('user_ratings_total'),
            
            # Contact
            'website': data.get('website'),
            'formatted_phone_number': data.get('formatted_phone_number'),
            'international_phone_number': data.get('international_phone_number'),
            'google_maps_url': data.get('url'),
            
            # Additional info
            'wheelchair_accessible': data.get('wheelchair_accessible_entrance'),
            'editorial_summary': data.get('editorial_summary', {}).get('overview') if data.get('editorial_summary') else None,
            'icon_url': data.get('icon'),
            
            # Opening hours
            'opening_hours_available': data.get('opening_hours', {}).get('open_now') if data.get('opening_hours') else None,
            
            # Metadata
            'collected_at': datetime.now().isoformat()
        }
        
        return poi_data
    
    def _generate_search_grid(self) -> List[Dict[str, float]]:
        """Generate search grid to ensure complete coverage."""
        # Use smaller grid than cafes since POIs are less dense
        lat_step = 5 / 111  # ~5km steps
        lng_step = 5 / 62
        
        grid_points = []
        for lat_offset in range(-3, 4):  # -15km to +15km
            for lng_offset in range(-3, 4):
                point = {
                    'lat': self.riga_center['lat'] + (lat_offset * lat_step),
                    'lng': self.riga_center['lng'] + (lng_offset * lng_step)
                }
                grid_points.append(point)
        
        return grid_points
    
    def collect_category(self, category: str, types: List[str]) -> List[Dict]:
        """Collect all POIs for a specific category using grid search."""
        print(f"\n📍 Collecting: {category}")
        print(f"   Types: {', '.join(types)}")
        
        category_pois = []
        seen_place_ids = set()
        
        # Generate search grid
        grid_points = self._generate_search_grid()
        print(f"   🗺️  Using {len(grid_points)} grid points for complete coverage")
        
        # Search for each type in this category
        for poi_type in types:
            print(f"   🔍 Searching for: {poi_type}")
            
            # Search at each grid point
            for point in grid_points:
                basic_pois = self.search_pois_by_type(
                    poi_type, 
                    point, 
                    radius=5000  # 5km radius at each point
                )
                
                # Add to category list (avoid duplicates)
                for poi in basic_pois:
                    place_id = poi.get('place_id')
                    if place_id and place_id not in seen_place_ids:
                        category_pois.append(poi)
                        seen_place_ids.add(place_id)
                
                time.sleep(0.1)  # Small delay between grid searches
            
            print(f"      Found {len([p for p in category_pois if poi_type in str(p.get('types', []))])} {poi_type}")
        
        print(f"   ✅ Total unique {category}: {len(category_pois)}")
        return category_pois
    
    def collect_all_pois(self):
        """Main collection method for all POI categories."""
        print("=" * 70)
        print("🗺️  RIGA POI COLLECTOR - Traffic Generators")
        print("=" * 70)
        print(f"\n📍 Center: ({self.riga_center['lat']}, {self.riga_center['lng']})")
        print(f"📋 Categories: {len(self.POI_CATEGORIES)}")
        
        all_basic_pois = {}
        
        # Collect basic data for each category
        for category, config in self.POI_CATEGORIES.items():
            pois = self.collect_category(category, config['types'])
            all_basic_pois[category] = pois
            time.sleep(0.5)
        
        # Summary
        total_pois = sum(len(pois) for pois in all_basic_pois.values())
        print(f"\n📊 Collection Summary:")
        for category, pois in all_basic_pois.items():
            print(f"   {category}: {len(pois)} POIs")
        print(f"   TOTAL: {total_pois} POIs")
        
        # Get detailed information
        print(f"\n🔍 Collecting detailed information...")
        
        for category, basic_pois in all_basic_pois.items():
            print(f"\n📋 Processing {category}...")
            
            for basic_poi in tqdm(basic_pois, desc=f"  {category}"):
                place_id = basic_poi.get('place_id')
                if not place_id:
                    continue
                
                details = self.get_place_details(place_id)
                poi_data = self.extract_poi_data(basic_poi, details, category)
                self.all_pois.append(poi_data)
        
        print(f"\n✅ Collection complete! Total POIs: {len(self.all_pois)}")
    
    def save_to_csv(self, filename: str = None):
        """Save collected POIs to CSV."""
        if not self.all_pois:
            print("⚠️  No data to save!")
            return
        
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'riga_pois_{timestamp}.csv'
        
        df = pd.DataFrame(self.all_pois)
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        
        print(f"\n💾 Saved {len(df)} POIs to: {filename}")
        print(f"📊 Columns: {len(df.columns)}")
        
        return filename
    
    def save_by_category(self):
        """Save separate CSV files for each category."""
        if not self.all_pois:
            print("⚠️  No data to save!")
            return
        
        df = pd.DataFrame(self.all_pois)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        files_created = []
        
        for category in self.POI_CATEGORIES.keys():
            category_df = df[df['category'] == category]
            if len(category_df) > 0:
                filename = f'riga_{category}_{timestamp}.csv'
                category_df.to_csv(filename, index=False, encoding='utf-8-sig')
                files_created.append(filename)
                print(f"   💾 {category}: {len(category_df)} POIs → {filename}")
        
        return files_created
    
    def print_statistics(self):
        """Print collection statistics."""
        if not self.all_pois:
            print("No data collected yet!")
            return
        
        df = pd.DataFrame(self.all_pois)
        
        print("\n" + "=" * 70)
        print("📊 POI COLLECTION STATISTICS")
        print("=" * 70)
        
        print(f"\n📍 Total POIs collected: {len(df)}")
        
        print(f"\n📋 By Category:")
        category_counts = df['category'].value_counts()
        for category, count in category_counts.items():
            print(f"   {category}: {count} ({count/len(df)*100:.1f}%)")
        
        print(f"\n⭐ Data Quality:")
        print(f"   POIs with ratings: {df['rating'].notna().sum()} ({df['rating'].notna().sum()/len(df)*100:.1f}%)")
        print(f"   POIs with addresses: {df['formatted_address'].notna().sum()} ({df['formatted_address'].notna().sum()/len(df)*100:.1f}%)")
        print(f"   POIs with websites: {df['website'].notna().sum()} ({df['website'].notna().sum()/len(df)*100:.1f}%)")
        print(f"   POIs with phones: {df['formatted_phone_number'].notna().sum()} ({df['formatted_phone_number'].notna().sum()/len(df)*100:.1f}%)")
        
        print(f"\n🏆 Top 5 Most Reviewed POIs:")
        top_reviewed = df.nlargest(5, 'user_ratings_total')[['name', 'category', 'rating', 'user_ratings_total']]
        for idx, row in top_reviewed.iterrows():
            print(f"   {row['name']} ({row['category']})")
            print(f"      ⭐ {row['rating']} ({int(row['user_ratings_total']) if pd.notna(row['user_ratings_total']) else 0} reviews)")
        
        print("=" * 70)


def main():
    """Main execution function."""
    print("=" * 70)
    print("🗺️  RIGA POI DATA COLLECTOR")
    print("   Collecting traffic generators: business centers, universities,")
    print("   tourist attractions, parks, and transport hubs")
    print("=" * 70)
    print()
    
    try:
        collector = RigaPOICollector()
        
        # Collect all POIs
        collector.collect_all_pois()
        
        # Print statistics
        collector.print_statistics()
        
        # Save data
        print("\n💾 Saving data...")
        main_file = collector.save_to_csv()
        
        print("\n📁 Also saving separate files by category...")
        category_files = collector.save_by_category()
        
        print("\n" + "=" * 70)
        print("✅ COLLECTION COMPLETE!")
        print("=" * 70)
        print(f"\n📁 Files created:")
        print(f"   Main file: {main_file}")
        print(f"   Category files: {len(category_files)}")
        
        print("\n💡 Next steps:")
        print("   1. Analyze POI distribution")
        print("   2. Calculate distances from cafes to POIs")
        print("   3. Use for feature engineering in your ML models")
        
    except ValueError as e:
        print(f"❌ Configuration error: {e}")
        print("Please make sure you have a .env file with GOOGLE_PLACES_API_KEY set.")
    except Exception as e:
        print(f"❌ An error occurred: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

